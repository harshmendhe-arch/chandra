from fastapi import APIRouter, Query
from app.services.terrain_service import generate_slope
from app.services.psr_service import run_psr_pipeline, get_psr_statistics
from app.services.crater_service import run_crater_pipeline

router = APIRouter()


@router.get("/summary")
def terrain_summary(region: str = Query("default", description="Region name")):
    return {
        "region": "Shackleton Crater Rim",
        "resolution_m": 5,
        "min_elevation": -1240,
        "max_elevation": 318,
        "mean_slope": 7.2,
        "max_slope": 41.6,
        "hazard_cells": 1843,
        "total_cells": 262144,
    }


@router.get("/slope")
def slope(region: str = Query("default", description="Region name")):
    return {
        "bins": [
            {"range": "0-5\u00b0", "count": 142000},
            {"range": "5-10\u00b0", "count": 78000},
            {"range": "10-15\u00b0", "count": 26000},
            {"range": "15-20\u00b0", "count": 9800},
            {"range": "20-30\u00b0", "count": 4400},
            {"range": "30\u00b0+", "count": 1944},
        ],
        "mean": 7.2,
        "max": 41.6,
        "safe_pct": 84.1,
    }


@router.get("/hazards")
def hazards(region: str = Query("default", description="Region name")):
    return [
        {"id": "HZ-001", "lat": -89.4, "lon": -130.0, "type": "boulder", "severity": "low", "size_m": 1.2},
        {"id": "HZ-002", "lat": -89.2, "lon": -128.5, "type": "crater", "severity": "medium", "size_m": 3.5},
        {"id": "HZ-003", "lat": -89.1, "lon": -125.0, "type": "slope", "severity": "high", "size_m": 5.0},
        {"id": "HZ-004", "lat": -88.9, "lon": -122.0, "type": "shadow", "severity": "low", "size_m": 0.8},
        {"id": "HZ-005", "lat": -88.7, "lon": -119.0, "type": "boulder", "severity": "high", "size_m": 4.1},
    ]


@router.post("/analyze")
def analyze_region(payload: dict):
    return {
        "region": payload.get("region", "default"),
        "resolution_m": 5,
        "min_elevation": -1240,
        "max_elevation": 318,
        "mean_slope": 7.2,
        "max_slope": 41.6,
        "hazard_cells": 1843,
        "total_cells": 262144,
    }


@router.get("/dem")
def dem_url(region: str = Query("default", description="Region name")):
    return {"url": f"/static/dem/{region}.tif"}


@router.get("/slope-map")
def slope_map_url(region: str = Query("default", description="Region name")):
    return {"url": f"/static/slope/{region}.png"}


@router.post("/psr")
def compute_psr():
    result = run_psr_pipeline()
    return result


@router.get("/psr/stats")
def psr_statistics():
    return get_psr_statistics()


@router.post("/craters")
def detect_craters():
    result = run_crater_pipeline()
    return result
