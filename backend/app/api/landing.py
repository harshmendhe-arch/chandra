from fastapi import APIRouter, HTTPException
import sqlite3
from pathlib import Path

router = APIRouter()

DB_PATH = (
    Path(__file__).resolve()
    .parent.parent
    / "database"
    / "sqlite.db"
)

SITES = [
    {"id": "LS-01", "name": "Malapert Plateau", "lat": -86.0, "lon": -2.9, "score": 92, "slope": 3.1, "roughness": 0.18, "illumination": 86, "status": "approved"},
    {"id": "LS-02", "name": "Connecting Ridge", "lat": -89.4, "lon": -136.0, "score": 88, "slope": 4.5, "roughness": 0.22, "illumination": 81, "status": "candidate"},
    {"id": "LS-03", "name": "de Gerlache Rim", "lat": -88.5, "lon": -68.7, "score": 79, "slope": 6.2, "roughness": 0.31, "illumination": 72, "status": "candidate"},
    {"id": "LS-04", "name": "Shackleton Floor", "lat": -89.9, "lon": 0.0, "score": 64, "slope": 9.8, "roughness": 0.44, "illumination": 12, "status": "rejected"},
    {"id": "LS-05", "name": "Haworth Crater", "lat": -87.5, "lon": -5.2, "score": 71, "slope": 7.0, "roughness": 0.36, "illumination": 38, "status": "candidate"},
    {"id": "LS-06", "name": "Faustini Edge", "lat": -87.3, "lon": 84.9, "score": 58, "slope": 11.2, "roughness": 0.51, "illumination": 9, "status": "rejected"},
]

def get_connection():
    return sqlite3.connect(DB_PATH)

@router.get("/sites")
def get_landing_sites():
    return SITES


@router.get("/sites/{site_id}")
def get_landing_site(site_id: str):
    for site in SITES:
        if site["id"] == site_id:
            return site
    raise HTTPException(status_code=404, detail="Landing site not found")


@router.post("/select")
def select_landing_sites(payload: dict):
    max_slope = payload.get("max_slope", 10)
    region = payload.get("region", "")
    results = [s for s in SITES if s["slope"] <= max_slope]
    return results[:3]


@router.post("/sites/{site_id}/approve")
def approve_landing_site(site_id: str):
    for site in SITES:
        if site["id"] == site_id:
            site["status"] = "approved"
            return site
    raise HTTPException(status_code=404, detail="Landing site not found")

if __name__ == "__main__":
    print("Landing API loaded successfully")