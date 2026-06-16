from fastapi import APIRouter, WebSocket
import asyncio
import random
import math
from datetime import datetime, timezone

router = APIRouter()

class TelemetrySimulator:
    def __init__(self):
        self.t = 0.0
        self.base_temp = -30.0
        self.base_radiation = 0.35
        self.base_pressure = 1.2
        self.base_voltage = 28.5
        self.base_current = 4.2
        self.base_battery = 85.0
        self.base_signal = -72.0

    def step(self):
        self.t += 0.1
        temp = self.base_temp + 15 * math.sin(self.t * 0.3) + random.uniform(-2, 2)
        radiation = self.base_radiation + 0.3 * math.sin(self.t * 0.5) + random.uniform(-0.05, 0.05)
        pressure = self.base_pressure + 0.05 * math.sin(self.t * 0.2) + random.uniform(-0.02, 0.02)
        voltage = self.base_voltage + 0.5 * math.sin(self.t * 0.1) + random.uniform(-0.1, 0.1)
        current = self.base_current + 0.3 * math.sin(self.t * 0.4) + random.uniform(-0.1, 0.1)
        battery = self.base_battery - 0.01 * self.t + random.uniform(-0.2, 0.2)
        signal = self.base_signal + 3 * math.sin(self.t * 0.15) + random.uniform(-1, 1)
        ice_prob = 0.5 + 0.3 * math.sin(self.t * 0.08) + 0.1 * math.sin(self.t * 0.25)
        risk = max(0, min(1, 0.3 + 0.2 * math.sin(self.t * 0.12) + random.uniform(-0.1, 0.1)))
        altitude = 100 + 2 * math.sin(self.t * 0.05) + random.uniform(-0.5, 0.5)
        speed = 0.5 + 0.3 * math.sin(self.t * 0.2) + random.uniform(-0.05, 0.05)
        heading = (self.t * 2) % 360
        vibration = 0.3 + 0.2 * math.sin(self.t * 0.7) + random.uniform(-0.05, 0.05)

        alerts = []
        if temp > -15:
            alerts.append({"id": "TEMP_HIGH", "severity": "warning", "message": "Temperature approaching critical threshold"})
        if battery < 20:
            alerts.append({"id": "BAT_LOW", "severity": "critical", "message": "Battery level critically low"})
        if radiation > 0.8:
            alerts.append({"id": "RAD_HIGH", "severity": "critical", "message": "Radiation spike detected"})
        if signal < -85:
            alerts.append({"id": "SIG_WEAK", "severity": "warning", "message": "Communication signal weakening"})
        if risk > 0.7:
            alerts.append({"id": "RISK_HIGH", "severity": "warning", "message": "Terrain risk elevated"})

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "temperature": round(temp, 2),
            "radiation": round(radiation, 3),
            "pressure": round(pressure, 2),
            "voltage": round(voltage, 2),
            "current": round(current, 2),
            "battery": round(max(0, min(100, battery)), 1),
            "signal_strength": round(signal, 1),
            "ice_probability": round(ice_prob, 3),
            "risk": round(risk, 3),
            "altitude": round(altitude, 1),
            "speed": round(speed, 2),
            "heading": round(heading, 1),
            "vibration": round(vibration, 3),
            "system_health": "nominal",
            "alerts": alerts,
            "mode": "autonomous" if random.random() > 0.1 else "manual",
        }

simulator = TelemetrySimulator()

@router.websocket("/ws/scada")
async def scada_stream(ws: WebSocket):
    await ws.accept()
    while True:
        try:
            data = simulator.step()
            await ws.send_json(data)
            await asyncio.sleep(1)
        except Exception:
            break
