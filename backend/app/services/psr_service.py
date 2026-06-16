import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import numpy as np
from app.config import RAW_DEM, PSR_MAP, CRATER_MAP, DOUBLY_SHADOWED_MAP


def run_psr_pipeline():
    from psr_mapping import (
        compute_psr,
        detect_craters_from_dem,
        find_doubly_shadowed,
    )

    psr_path = compute_psr(RAW_DEM, PSR_MAP)
    crater_path, crater_raster = detect_craters_from_dem(RAW_DEM, CRATER_MAP)
    shadowed_path = find_doubly_shadowed(
        psr_path, crater_raster, DOUBLY_SHADOWED_MAP
    )

    return {
        "psr_map": str(psr_path),
        "crater_map": str(crater_path),
        "doubly_shadowed_map": str(shadowed_path),
        "status": "complete",
    }


def get_psr_statistics():
    import rasterio

    with rasterio.open(PSR_MAP) as src:
        psr = src.read(1)
    total = int(np.sum(~np.isnan(psr.astype(float))))
    psr_pixels = int(np.sum(psr == 1))
    return {
        "total_pixels": total,
        "psr_pixels": psr_pixels,
        "psr_percentage": round(100 * psr_pixels / max(total, 1), 2),
    }
