import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import (
    HAZARD_MAP,
    SLOPE_MAP,
    TERRAIN_ICE_SCORE,
    SOLAR_ACCESS_MAP,
    PSR_MAP,
    OPTIMAL_PATH,
)
from path_optimizer import (
    build_cost_graph,
    find_optimal_path,
    save_path_geojson,
    GRAPH_CACHE,
)

_graph_built = False


def _ensure_graph():
    global _graph_built
    if not _graph_built:
        build_cost_graph(
            HAZARD_MAP, SLOPE_MAP, TERRAIN_ICE_SCORE, SOLAR_ACCESS_MAP, PSR_MAP
        )
        _graph_built = True


def run_path_planning_service(start_row=50, start_col=50, goal_row=450, goal_col=450):
    missing = [str(p) for p in [HAZARD_MAP, SLOPE_MAP] if not p.exists()]
    if missing:
        return {"status": "error", "missing": missing}

    _ensure_graph()

    cols = GRAPH_CACHE.get("cols", 1)
    start_node = start_row * cols + start_col
    goal_node = goal_row * cols + goal_col

    result = find_optimal_path(start_node, goal_node)
    if result["status"] == "success":
        save_path_geojson(result["path"], OPTIMAL_PATH)
        result["geojson_file"] = str(OPTIMAL_PATH)
    return result


def get_path_geojson():
    if OPTIMAL_PATH.exists():
        return {"status": "available", "file": str(OPTIMAL_PATH)}
    return {"status": "not_generated"}
