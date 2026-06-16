from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.terrain import router as terrain_router
from app.api.landing import router as landing_router
from app.api.rover import router as rover_router
from app.api.radar import router as radar_router
from app.api.analysis import router as analysis_router

app = FastAPI(
    title="Chandrayaan-2 Lunar South Pole Ice Explorer",
    description="""
    ISRO National Hackathon — Detection and Characterization of Subsurface Ice
    in Lunar South Polar Regions Using Chandrayaan-2 Radar and Imagery Data.

    Core Modules:
    - PSR & Doubly-Shadowed Crater Mapping (illumination models + OHRC)
    - Crater Morphology Analysis (TMC-2 / OHRC edge detection)
    - DFSAR Radar Polarimetry (CPR, DOP, Stokes Parameters)
    - Subsurface Ice Detection (CPR > 1.0 & DOP < 0.13 criteria)
    - Ice Volume Estimation (Rayleigh dielectric mixing model, top 5 m)
    - Terrain Hazard + Ice Proximity Evaluation
    - Solar-Constrained Safe Path Planning (A* with weighted costs)
    - Landing Site Selection & Suitability Scoring
    """,
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(terrain_router, prefix="/terrain", tags=["Terrain"])
app.include_router(landing_router, prefix="/landing", tags=["Landing"])
app.include_router(rover_router, prefix="/rover", tags=["Rover"])
app.include_router(radar_router, prefix="/radar", tags=["Radar"])
app.include_router(analysis_router, prefix="/analysis", tags=["Analysis"])


@app.get("/")
def root():
    return {
        "project": "Lunar South Pole Ice Explorer",
        "mission": "Detection and Characterization of Subsurface Ice using Chandrayaan-2 DFSAR & OHRC",
        "status": "running",
        "modules": [
            "PSR Mapping",
            "Doubly-Shadowed Crater Detection",
            "Crater Morphology (TMC-2/OHRC)",
            "DFSAR Radar (CPR, DOP, Stokes)",
            "Ice Detection & Volume Estimation",
            "Terrain Hazard + Ice Proximity",
            "Solar-Constrained Path Planning",
            "Landing Site Selection",
        ],
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "backend": "online",
        "datasets": ["DFSAR L-band", "TMC-2 Ortho", "DEM 5m", "OHRC"],
        "pipelines": ["PSR", "Crater", "Ice Detection", "Volume Estimation"],
    }
