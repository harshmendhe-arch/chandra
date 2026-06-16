import numpy as np
import rasterio
import networkx as nx
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
HAZARD_MAP = BASE_DIR / "data/processed/hazard_map.tif"
SLOPE_MAP = BASE_DIR / "data/processed/slope_map.tif"
TERRAIN_ICE_SCORE = BASE_DIR / "data/processed/terrain_ice_score.tif"
LANDING_MAP = BASE_DIR / "data/processed/landing_map.tif"
SOLAR_MAP = BASE_DIR / "data/processed/solar_access.tif"
PSR_MAP = BASE_DIR / "data/processed/psr_map.tif"
OUTPUT_PATH = BASE_DIR / "outputs/rover_paths/optimal_path.geojson"
GRAPH_CACHE = {}


def compute_solar_access(dem_path, output_path):
    print("Computing solar access map...")
    with rasterio.open(dem_path) as src:
        dem = src.read(1).astype(np.float32)
        profile = src.profile

    nodata = src.nodata
    if nodata is not None:
        dem = np.where(dem == nodata, np.nan, dem)

    rows, cols = dem.shape
    solar = np.full_like(dem, np.nan, dtype=np.float32)
    for r in range(rows):
        for c in range(cols):
            if np.isnan(dem[r, c]):
                continue
            horizon = -90.0
            max_dist = 500
            for dr in range(-max_dist, max_dist + 1):
                for dc in range(-max_dist, max_dist + 1):
                    if dr == 0 and dc == 0:
                        continue
                    dist = np.sqrt(dr**2 + dc**2)
                    if dist > max_dist:
                        continue
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < rows and 0 <= cc < cols:
                        if np.isnan(dem[rr, cc]):
                            continue
                        dh = dem[rr, cc] - dem[r, c]
                        elev = np.degrees(np.arctan2(dh, dist * 5.0))
                        if elev > horizon:
                            horizon = elev
            solar[r, c] = horizon

    solar_min = np.nanmin(solar)
    solar_max = np.nanmax(solar)
    solar_norm = np.where(
        ~np.isnan(solar),
        np.clip((solar - solar_min) / (solar_max - solar_min + 1e-6), 0, 1),
        np.nan,
    )

    profile.update(dtype=rasterio.float32, nodata=np.nan)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(solar_norm, 1)
    print(f"Solar access map saved to {output_path}")
    return output_path


def build_cost_graph(
    hazard_path, slope_path, terrain_ice_path, solar_path, psr_path, step=10
):
    print("Building weighted graph for path planning...")
    with rasterio.open(hazard_path) as src:
        hazard = src.read(1)
        profile = src.profile
        transform = src.transform
        height, width = hazard.shape

    with rasterio.open(slope_path) as src:
        slope = src.read(1).astype(np.float32)

    solar = np.ones_like(slope, dtype=np.float32) * 0.5
    if Path(solar_path).exists():
        with rasterio.open(solar_path) as src:
            s = src.read(1).astype(np.float32)
            if s.shape == slope.shape:
                solar = np.nan_to_num(s, nan=0.5)

    psr = np.zeros_like(slope, dtype=bool)
    if Path(psr_path).exists():
        with rasterio.open(psr_path) as src:
            p = src.read(1)
            if p.shape == slope.shape:
                psr = p > 0

    ice_score = np.zeros_like(slope, dtype=np.float32)
    if Path(terrain_ice_path).exists():
        with rasterio.open(terrain_ice_path) as src:
            tis = src.read(1).astype(np.float32)
            if tis.shape == slope.shape:
                ice_score = np.nan_to_num(tis, nan=0)

    G = nx.DiGraph()
    rows = (height + step - 1) // step
    cols = (width + step - 1) // step

    for r in range(rows):
        for c in range(cols):
            pr = r * step
            pc = c * step
            if pr >= height or pc >= width:
                continue
            if hazard[pr, pc] >= 3:
                continue
            if psr[pr, pc]:
                continue

            node_id = r * cols + c
            slope_cost = min(slope[pr, pc] / 15.0, 1.0)
            solar_benefit = solar[pr, pc]
            ice_attract = ice_score[pr, pc]
            hazard_penalty = hazard[pr, pc] * 0.25
            travel_cost = slope_cost + hazard_penalty + 0.3 * (1 - solar_benefit)
            node_weight = max(travel_cost - 0.5 * ice_attract, 0.01)

            G.add_node(
                node_id,
                row=pr,
                col=pc,
                lat=pr,
                lon=pc,
                weight=node_weight,
                ice_score=float(ice_score[pr, pc]),
                solar=float(solar_benefit),
            )

    for r in range(rows):
        for c in range(cols):
            node_id = r * cols + c
            if node_id not in G:
                continue
            for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    neighbor_id = nr * cols + nc
                    if neighbor_id in G:
                        w1 = G.nodes[node_id]["weight"]
                        w2 = G.nodes[neighbor_id]["weight"]
                        dist = np.sqrt(dr**2 + dc**2) * step * 5.0
                        edge_cost = dist * (w1 + w2) / 2.0
                        G.add_edge(node_id, neighbor_id, weight=edge_cost)

    print(f"Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    GRAPH_CACHE["graph"] = G
    GRAPH_CACHE["rows"] = rows
    GRAPH_CACHE["cols"] = cols
    return G


def find_optimal_path(start_node, goal_node):
    G = GRAPH_CACHE.get("graph")
    if G is None:
        return {"status": "error", "message": "Graph not built"}

    try:
        path = nx.astar_path(G, start_node, goal_node, weight="weight")
        total_cost = sum(
            G.edges[path[i], path[i + 1]]["weight"]
            for i in range(len(path) - 1)
        )
        path_coords = [
            [float(G.nodes[n]["lon"]), float(G.nodes[n]["lat"])]
            for n in path
        ]
        return {
            "status": "success",
            "path": path_coords,
            "nodes": path,
            "total_cost": round(total_cost, 2),
            "num_waypoints": len(path),
        }
    except nx.NetworkXNoPath:
        return {"status": "error", "message": "No path found"}


def save_path_geojson(path_coords, output_path):
    geojson = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "LineString",
                    "coordinates": path_coords,
                },
                "properties": {"type": "optimal_rover_path"},
            }
        ],
    }
    import json

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(geojson, f, indent=2)
    return output_path


def run_path_planning(
    start_row=50, start_col=50, goal_row=450, goal_col=450
):
    inputs = [HAZARD_MAP, SLOPE_MAP]
    missing = [str(p) for p in inputs if not p.exists()]
    if missing:
        return {"status": "error", "missing": missing}

    solar_path = SOLAR_MAP
    if not solar_path.exists():
        solar_path = compute_solar_access(
            BASE_DIR / "data/raw/dem/LM7_final_adj_5mpp_surf.tif",
            solar_path,
        )

    G = build_cost_graph(
        HAZARD_MAP, SLOPE_MAP, TERRAIN_ICE_SCORE, solar_path, PSR_MAP
    )

    cols = GRAPH_CACHE.get("cols", 1)
    start_node = start_row * cols + start_col
    goal_node = goal_row * cols + goal_col

    result = find_optimal_path(start_node, goal_node)
    if result["status"] == "success":
        save_path_geojson(result["path"], OUTPUT_PATH)
        result["geojson_file"] = str(OUTPUT_PATH)
    return result


if __name__ == "__main__":
    result = run_path_planning()
    print(result)
