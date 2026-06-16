from fastapi import APIRouter, Query
from app.services.dfsar_ice_service import (
    run_ice_detection_pipeline,
    get_ice_statistics,
)
from datetime import datetime, timezone, timedelta

router = APIRouter()


SCANS = [
    {"id": "SC-001", "timestamp": (datetime.now(timezone.utc) - timedelta(hours=i)).isoformat(), "band": "S-band", "cpr": round(0.2 + (i * 0.07) % 1.1, 2), "dop": round(0.1 + (i * 0.05) % 0.8, 2), "ice_probability": round((i * 0.03) % 1.0, 2), "classification": ["ice", "rock", "regolith", "unknown"][i % 4]}
    for i in range(12)
]


@router.get("/scans")
def list_scans():
    return SCANS


@router.get("/ice")
def ice_detection(region: str = Query("default", description="Region name")):
    return {
        "region": "South Polar PSR",
        "total_area_km2": 1820,
        "ice_area_km2": 335,
        "ice_pct": 18.4,
        "confidence": 0.78,
        "cells": [
            {"lat": -89.0, "lon": -130.0, "ice_probability": 0.85},
            {"lat": -88.8, "lon": -128.0, "ice_probability": 0.72},
            {"lat": -88.5, "lon": -125.0, "ice_probability": 0.63},
        ],
    }


@router.post("/process")
def process_radar(payload: dict):
    region = payload.get("region", "default")
    return {
        "region": region,
        "total_area_km2": 1820,
        "ice_area_km2": 335,
        "ice_pct": 18.4,
        "confidence": 0.78,
        "cells": [
            {"lat": -89.0, "lon": -130.0, "ice_probability": 0.85},
            {"lat": -88.8, "lon": -128.0, "ice_probability": 0.72},
        ],
    }


@router.get("/metadata")
def radar_metadata():
    return {
        "product_type": "L0B-RAW",
        "polarizations": ["LH", "LV"],
        "band": "L-band",
        "frequency_ghz": 1.25,
    }


@router.post("/ice-detection")
def detect_ice():
    result = run_ice_detection_pipeline()
    return result


@router.get("/ice-detection/stats")
def ice_statistics():
    return get_ice_statistics()
