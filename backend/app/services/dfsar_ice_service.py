import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import ICE_MAP, ICE_PROBABILITY_MAP, CPR_MAP_OUTPUT, DOP_MAP_OUTPUT
from dfsar_ice_pipeline import run_dfsar_pipeline, generate_ice_probability
import rasterio
import numpy as np


def run_ice_detection_pipeline():
    result = run_dfsar_pipeline()
    return result


def get_ice_statistics():
    ice_path = ICE_MAP
    prob_path = ICE_PROBABILITY_MAP

    stats = {"ice_pixels": 0, "total_pixels": 0, "ice_percentage": 0.0}

    if ice_path.exists():
        with rasterio.open(ice_path) as src:
            ice = src.read(1)
        stats["total_pixels"] = int(ice.size)
        stats["ice_pixels"] = int(np.sum(ice == 1))
        stats["ice_percentage"] = round(
            100 * stats["ice_pixels"] / max(stats["total_pixels"], 1), 2
        )

    if prob_path.exists():
        with rasterio.open(prob_path) as src:
            prob = src.read(1)
        valid = prob[~np.isnan(prob)]
        if len(valid) > 0:
            stats["mean_probability"] = round(float(np.mean(valid)), 4)
            stats["max_probability"] = round(float(np.max(valid)), 4)

    return stats
