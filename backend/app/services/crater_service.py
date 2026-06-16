import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import CRATER_MAP, MORPHOLOGY_OUTPUT, TMC2_ORTHO, RAW_DEM
from crater_morphology import (
    detect_craters_tmc2,
    save_morphology_report,
)


def run_crater_pipeline():
    img_path = TMC2_ORTHO
    if not img_path.exists():
        img_path = RAW_DEM

    morphologies, _ = detect_craters_tmc2(img_path, CRATER_MAP, RAW_DEM)
    save_morphology_report(morphologies, MORPHOLOGY_OUTPUT)
    return {
        "crater_count": len(morphologies),
        "report": str(MORPHOLOGY_OUTPUT),
        "status": "complete",
    }
