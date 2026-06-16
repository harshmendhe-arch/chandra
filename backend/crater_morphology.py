import numpy as np
import rasterio
from pathlib import Path
from scipy.ndimage import gaussian_filter, label, binary_fill_holes
from scipy import ndimage

BASE_DIR = Path(__file__).resolve().parent.parent
DEM_PATH = BASE_DIR / "data/raw/dem/LM7_final_adj_5mpp_surf.tif"
TMC2_ORTHO_PATH = BASE_DIR / "data/raw/tmc2/ch2_tmc_ndn_20250430T1953404961_d_oth_d18/data/derived/20250430/ch2_tmc_ndn_20250430T1953404961_d_oth_d18.tif"
CRATER_OUTPUT = BASE_DIR / "data/processed/craters.tif"
MORPHOLOGY_OUTPUT = BASE_DIR / "outputs/reports/crater_morphology_report.txt"


def detect_craters_tmc2(image_path, output_path, dem_path=None):
    print("Loading TMC-2 orthoimage for crater detection...")
    with rasterio.open(image_path) as src:
        img = src.read(1).astype(np.float32)
        profile = src.profile
        transform = src.transform

    nodata = src.nodata
    if nodata is not None:
        img = np.where(img == nodata, np.nan, img)

    img_smooth = gaussian_filter(np.nan_to_num(img, nan=np.nanmedian(img)), sigma=2)
    edges = np.abs(ndimage.sobel(img_smooth, axis=0)) + np.abs(
        ndimage.sobel(img_smooth, axis=1)
    )
    edge_thresh = np.nanpercentile(edges, 90)
    edge_mask = edges > edge_thresh

    filled = binary_fill_holes(edge_mask)
    labeled, n_features = label(filled)

    crater_mask = np.zeros_like(img, dtype=np.uint16)
    morphologies = []

    print(f"Analyzing {n_features} candidate features...")
    for feat_id in range(1, n_features + 1):
        mask = labeled == feat_id
        size = int(np.sum(mask))
        if size < 50 or size > 500000:
            continue

        ys, xs = np.where(mask)
        cy, cx = np.mean(ys), np.mean(xs)
        radius_pixels = np.sqrt(size / np.pi)
        diameter_pixels = 2 * radius_pixels
        xres = abs(transform.a) if hasattr(transform, "a") else 5.0
        diameter_m = diameter_pixels * xres

        circularity = 4 * np.pi * size / (max(1, (ndimage.binary_perimeter(mask))))
        eccentricity = np.sqrt(
            1
            - (np.min(np.linalg.eigvalsh(np.cov(np.column_stack([xs, ys]).T))[-2:]))
            / (
                max(
                    1e-10,
                    np.max(np.linalg.eigvalsh(np.cov(np.column_stack([xs, ys]).T))[-2:]),
                )
            )
        )
        is_crater = circularity > 0.6 and eccentricity < 0.85

        depth_m = 0.0
        wall_slope = 0.0
        if is_crater and dem_path and dem_path.exists():
            try:
                with rasterio.open(dem_path) as dem_src:
                    dem_window = dem_src.read(
                        1,
                        window=(
                            (max(0, int(cy - 2 * radius_pixels)),
                             min(dem_src.height, int(cy + 2 * radius_pixels))),
                            (max(0, int(cx - 2 * radius_pixels)),
                             min(dem_src.width, int(cx + 2 * radius_pixels))),
                        ),
                    )
                    if dem_window.size > 0:
                        rim = np.nanpercentile(dem_window, 90)
                        floor = np.nanpercentile(dem_window, 10)
                        depth_m = rim - floor
                        wall_slope = np.degrees(
                            np.arctan(depth_m / max(diameter_m / 2, 1))
                        )
            except Exception:
                pass

        if is_crater:
            crater_mask[mask] = feat_id
            morphologies.append(
                {
                    "id": int(feat_id),
                    "center_row": int(round(cy)),
                    "center_col": int(round(cx)),
                    "diameter_m": round(diameter_m, 1),
                    "depth_m": round(depth_m, 2),
                    "wall_slope_deg": round(wall_slope, 2),
                    "circularity": round(circularity, 3),
                    "eccentricity": round(eccentricity, 3),
                    "area_pixels": int(size),
                }
            )

    profile.update(dtype=rasterio.uint16, nodata=0, count=1)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(crater_mask, 1)

    print(f"Craters detected: {len(morphologies)}")
    return morphologies, crater_mask


def save_morphology_report(morphologies, output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not morphologies:
        with open(output_path, "w") as f:
            f.write("CRATER MORPHOLOGY REPORT\nNo craters detected.\n")
        return

    diameters = [c["diameter_m"] for c in morphologies]
    depths = [c["depth_m"] for c in morphologies if c["depth_m"] > 0]
    slopes = [c["wall_slope_deg"] for c in morphologies if c["wall_slope_deg"] > 0]

    lines = [
        "=" * 60,
        "CRATER MORPHOLOGY ANALYSIS REPORT",
        f"Total craters identified: {len(morphologies)}",
        "=" * 60,
        "",
        "--- Size Distribution ---",
        f"  Mean diameter: {np.mean(diameters):.1f} m",
        f"  Min diameter:  {np.min(diameters):.1f} m",
        f"  Max diameter:  {np.max(diameters):.1f} m",
        f"  Std dev:       {np.std(diameters):.1f} m",
        "",
    ]

    if depths:
        lines += [
            "--- Depth Distribution ---",
            f"  Mean depth: {np.mean(depths):.2f} m",
            f"  Max depth:  {np.max(depths):.2f} m",
            "",
        ]

    if slopes:
        lines += [
            "--- Wall Slope Distribution ---",
            f"  Mean wall slope: {np.mean(slopes):.2f} deg",
            f"  Max wall slope:  {np.max(slopes):.2f} deg",
            "",
        ]

    lines += [
        "--- Individual Crater Details ---",
    ]
    for c in sorted(morphologies, key=lambda x: x["diameter_m"], reverse=True)[:50]:
        lines.append(
            f"  ID {c['id']:4d} | Dia: {c['diameter_m']:7.1f} m | "
            f"Depth: {c['depth_m']:5.2f} m | Wall: {c['wall_slope_deg']:5.1f} deg | "
            f"Circ: {c['circularity']:.2f} | Ecc: {c['eccentricity']:.2f}"
        )

    with open(output_path, "w") as f:
        f.write("\n".join(lines))
    print(f"Morphology report saved to {output_path}")


def run_crater_pipeline():
    img_path = TMC2_ORTHO_PATH
    if not img_path.exists():
        img_path = DEM_PATH
        print("TMC-2 orthoimage not found, using DEM for crater detection.")
        if not img_path.exists():
            print("No input data found for crater detection.")
            return {"status": "error", "message": "No input data available"}

    morphologies, _ = detect_craters_tmc2(
        img_path, CRATER_OUTPUT, DEM_PATH
    )
    save_morphology_report(morphologies, MORPHOLOGY_OUTPUT)
    return {
        "crater_count": len(morphologies),
        "report": str(MORPHOLOGY_OUTPUT),
        "status": "complete",
    }


if __name__ == "__main__":
    result = run_crater_pipeline()
    print(result)
