from fastapi import APIRouter, Query
from app.services.path_service import (
    run_path_planning_service,
    get_path_geojson,
)
from datetime import datetime, timezone, timedelta
from typing import Optional

router = APIRouter()


@router.get("/overview")
def overview():
    return {
        "rover_status": "nominal",
        "battery": 82,
        "distance_traveled_m": 14230,
        "hazards_detected": 37,
        "landing_candidates": 6,
        "ice_coverage_pct": 18.4,
        "uptime_hours": 412,
        "active_alerts": 2,
    }


@router.get("/telemetry")
def telemetry():
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "battery": 78.5,
        "temperature": -32.1,
        "speed": 0.08,
        "heading": 180,
        "lat": -89.42,
        "lon": -135.6,
        "signal": 72.3,
        "status": "nominal",
    }


@router.get("/telemetry/history")
def telemetry_history():
    now = datetime.now(timezone.utc)
    return [
        {
            "timestamp": (now - timedelta(minutes=30 - i)).isoformat(),
            "battery": round(70 + (i / 30) * 12, 1),
            "temperature": round(-34 + (i % 10) * 0.5, 1),
            "speed": round(0.02 + (i % 5) * 0.02, 3),
            "heading": (i * 12) % 360,
            "lat": -89.42,
            "lon": -135.6,
            "signal": round(65 + (i % 15), 1),
            "status": "nominal",
        }
        for i in range(30)
    ]


@router.get("/path")
def rover_path():
    return {"message": "Rover path planner - use POST /rover/plan to compute"}


@router.post("/plan")
def plan_path(
    start: Optional[str] = Query(None, description="Start coords as 'lat,lon'"),
    goal: Optional[str] = Query(None, description="Goal coords as 'lat,lon'"),
    start_row: int = Query(50, description="Start grid row"),
    start_col: int = Query(50, description="Start grid col"),
    goal_row: int = Query(450, description="Goal grid row"),
    goal_col: int = Query(450, description="Goal grid col"),
):
    result = run_path_planning_service(start_row, start_col, goal_row, goal_col)
    return result


@router.get("/plans")
def list_plans():
    return []


@router.get("/plan/geojson")
def get_planned_path():
    data = get_path_geojson()
    return data
