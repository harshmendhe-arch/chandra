from fastapi import APIRouter, HTTPException
from pathlib import Path
import sys
from datetime import datetime, timezone, timedelta

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import (
    MORPHOLOGY_OUTPUT,
    TERRAIN_REPORT,
    ICE_VOLUME_REPORT,
)

router = APIRouter()

REPORTS = [
    {"id": "RP-2401", "title": "Daily Terrain Hazard Survey", "type": "terrain", "created_at": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(), "status": "final", "summary": "1,843 hazard cells classified; 84.1% terrain rated traversable."},
    {"id": "RP-2402", "title": "Landing Site Trade Study", "type": "landing", "created_at": (datetime.now(timezone.utc) - timedelta(days=2)).isoformat(), "status": "final", "summary": "6 candidate sites scored; Malapert Plateau recommended (92)."},
    {"id": "RP-2403", "title": "DFSAR Ice Distribution", "type": "radar", "created_at": (datetime.now(timezone.utc) - timedelta(days=5)).isoformat(), "status": "draft", "summary": "Polar PSR ice coverage estimated at 18.4% (conf 0.78)."},
]


@router.get("")
def list_reports():
    return REPORTS


@router.get("/summary")
def summary():
    return {"report": "Mission Summary"}


@router.get("/terrain")
def terrain_report():
    report_path = TERRAIN_REPORT
    if report_path.exists():
        return {"report": report_path.read_text(), "file": str(report_path)}
    return {"report": "Terrain report not yet generated"}


@router.get("/crater-morphology")
def crater_report():
    report_path = MORPHOLOGY_OUTPUT
    if report_path.exists():
        return {"report": report_path.read_text(), "file": str(report_path)}
    return {"report": "Crater morphology report not yet generated"}


@router.get("/ice-volume")
def ice_volume_report():
    report_path = ICE_VOLUME_REPORT
    if report_path.exists():
        return {"report": report_path.read_text(), "file": str(report_path)}
    return {"report": "Ice volume report not yet generated"}


@router.post("/generate")
def generate_report(payload: dict):
    new_id = f"RP-{len(REPORTS) + 2404}"
    report = {
        "id": new_id,
        "title": payload.get("title", "Untitled Report"),
        "type": payload.get("type", "general"),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "draft",
        "summary": "Report generated successfully.",
    }
    REPORTS.append(report)
    return report


@router.get("/{report_id}/download")
def download_report(report_id: str):
    return {"url": f"/static/reports/{report_id}.pdf"}


@router.get("/{report_id}")
def get_report(report_id: str):
    for r in REPORTS:
        if r["id"] == report_id:
            return r
    raise HTTPException(status_code=404, detail="Report not found")
