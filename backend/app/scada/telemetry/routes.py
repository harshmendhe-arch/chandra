from fastapi import APIRouter, Query
from datetime import datetime, timezone, timedelta
import random
import math

router = APIRouter()

TELEMETRY_HISTORY = []

for i in range(60):
    t = i * 0.1
    TELEMETRY_HISTORY.append({
        "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=60 - i)).isoformat(),
        "temperature": round(-30 + 15 * math.sin(t * 0.3) + random.uniform(-2, 2), 2),
        "radiation": round(0.35 + 0.3 * math.sin(t * 0.5) + random.uniform(-0.05, 0.05), 3),
        "battery": round(85 - 0.01 * t * 10 + random.uniform(-0.5, 0.5), 1),
        "pressure": round(1.2 + 0.05 * math.sin(t * 0.2) + random.uniform(-0.02, 0.02), 2),
        "signal_strength": round(-72 + 3 * math.sin(t * 0.15) + random.uniform(-1, 1), 1),
        "ice_probability": round(0.5 + 0.3 * math.sin(t * 0.08) + 0.1 * math.sin(t * 0.25), 3),
    })

@router.get("/status")
def system_status():
    return {
        "system": "SCADA Online",
        "subsystems": {
            "power": {"status": "nominal", "voltage": 28.5, "current": 4.2},
            "communication": {"status": "nominal", "signal": -72.0, "link": "established"},
            "thermal": {"status": "nominal", "temp": -28.5},
            "propulsion": {"status": "standby", "thrusters": "idle"},
            "science": {"status": "active", "instruments": ["DFSAR", "OHRC", "Spectrometer"]},
            "navigation": {"status": "nominal", "mode": "autonomous"},
        },
        "uptime_seconds": 86400 + random.randint(0, 3600),
        "mode": "autonomous",
    }

@router.get("/history")
def telemetry_history(
    minutes: int = Query(30, ge=1, le=1440),
    metric: str = Query("temperature", regex="^(temperature|radiation|battery|pressure|signal_strength|ice_probability)$"),
):
    recent = TELEMETRY_HISTORY[-min(minutes, len(TELEMETRY_HISTORY)):]
    return {
        "metric": metric,
        "count": len(recent),
        "data": [
            {"timestamp": p["timestamp"], "value": p[metric]}
            for p in recent
        ],
    }

@router.get("/alerts")
def get_alerts():
    return {
        "active_alerts": [
            {"id": "TEMP_WARN", "severity": "info", "message": "Temperature nominal", "timestamp": datetime.now(timezone.utc).isoformat()},
        ],
        "history": [
            {"id": "SYS_START", "severity": "info", "message": "SCADA system initialized", "timestamp": (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()},
            {"id": "MODE_AUTO", "severity": "info", "message": "Switched to autonomous mode", "timestamp": (datetime.now(timezone.utc) - timedelta(hours=23)).isoformat()},
        ],
    }

@router.get("/components")
def component_status():
    return {
        "components": [
            {"name": "DFSAR Radar", "status": "active", "power_w": 85, "temp_c": -25},
            {"name": "OHRC Camera", "status": "active", "power_w": 45, "temp_c": -20},
            {"name": "Spectrometer", "status": "standby", "power_w": 12, "temp_c": -30},
            {"name": "Communication Antenna", "status": "active", "power_w": 30, "temp_c": -35},
            {"name": "Navigation System", "status": "active", "power_w": 25, "temp_c": -28},
            {"name": "Thermal Regulator", "status": "active", "power_w": 40, "temp_c": -15},
        ],
    }
