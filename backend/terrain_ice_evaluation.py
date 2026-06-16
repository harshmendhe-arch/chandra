import numpy as np
import rasterio
from pathlib import Path
from scipy.ndimage import distance_transform_edt

BASE_DIR = Path(__file__).resolve().parent.parent
HAZARD_MAP = BASE_DIR / "data/processed/hazard_map.tif"
SLOPE_MAP = BASE_DIR / "data/processed/slope_map.tif"
ICE_MAP = BASE_DIR / "data/processed/ice_detection.tif"
LANDING_MAP = BASE_DIR / "data/processed/landing_map.tif"
OUTPUT_PATH = BASE_DIR / "data/processed/terrain_ice_score.tif"
REPORT_PATH = BASE_DIR / "outputs/reports/terrain_ice_evaluation.txt"


def compute_terrain_ice_score(
    hazard_path,
    slope_path,
    ice_path,
    landing_path,
    output_path,
    report_path,
):
    print("Loading terrain and ice data for combined evaluation...")

    with rasterio.open(hazard_path) as src:
        hazard = src.read(1).astype(np.float32)
        profile = src.profile
    with rasterio.open(slope_path) as src:
        slope = src.read(1).astype(np.float32)
    with rasterio.open(landing_path) as src:
        landing = src.read(1).astype(np.float32)

    ice_present = np.zeros_like(slope, dtype=bool)
    if ice_path.exists():
        with rasterio.open(ice_path) as src:
            ice = src.read(1)
            if ice.dtype == np.uint8 or ice.dtype == np.bool_:
                ice_present = ice > 0
            else:
                ice_present = ice > 0.5

    safe_mask = hazard == 0
    moderate_mask = (hazard >= 1) & (hazard <= 2)
    hazardous_mask = hazard >= 3

    ice_distance = np.zeros_like(slope, dtype=np.float32)
    if ice_present.any():
        ice_distance = distance_transform_edt(~ice_present.astype(bool)).astype(
            np.float32
        )

    ice_proximity_score = np.clip(1.0 - ice_distance / 500.0, 0, 1)

    score = np.full_like(slope, 0, dtype=np.float32)
    score[safe_mask] = 0.6
    score[moderate_mask] = 0.3

    score_ice = score + 0.4 * ice_proximity_score
    score = np.clip(score_ice, 0, 1)

    score[landing == 100] = np.maximum(score[landing == 100], 0.8)
    score[hazardous_mask] = 0.1

    score = np.where(np.isnan(slope), np.nan, score)

    profile.update(dtype=rasterio.float32, nodata=np.nan)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(score, 1)

    safe_pixels = int(np.sum((score >= 0.7) & ~np.isnan(score)))
    moderate_pixels = int(
        np.sum((score >= 0.3) & (score < 0.7) & ~np.isnan(score))
    )
    unsuitable_pixels = int(np.sum((score < 0.3) & ~np.isnan(score)))
    total_valid = safe_pixels + moderate_pixels + unsuitable_pixels

    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w") as f:
        f.write(
            f"""TERRAIN + ICE PROXIMITY EVALUATION
{'=' * 45}

Score categories:
  Safe terrain + ice-proximal (>=0.7): {safe_pixels} px ({100 * safe_pixels / max(total_valid, 1):.1f}%)
  Moderate (0.3-0.7):                {moderate_pixels} px ({100 * moderate_pixels / max(total_valid, 1):.1f}%)
  Unsuitable (<0.3):                  {unsuitable_pixels} px ({100 * unsuitable_pixels / max(total_valid, 1):.1f}%)

Mean score: {np.nanmean(score):.3f}
Max score:  {np.nanmax(score):.3f}
Min score:  {np.nanmin(score):.3f}
"""
        )

    print(f"Safe zones: {safe_pixels}, Moderate: {moderate_pixels}, "
          f"Unsuitable: {unsuitable_pixels}")
    return output_path, report_path


def run_evaluation():
    paths = [HAZARD_MAP, SLOPE_MAP, LANDING_MAP]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        print(f"Missing input files: {missing}")
        return {"status": "error", "missing": missing}

    output_path, report_path = compute_terrain_ice_score(
        HAZARD_MAP, SLOPE_MAP, ICE_MAP, LANDING_MAP, OUTPUT_PATH, REPORT_PATH
    )
    return {
        "score_map": str(output_path),
        "report": str(report_path),
        "status": "complete",
    }


if __name__ == "__main__":
    result = run_evaluation()
    print(result)
