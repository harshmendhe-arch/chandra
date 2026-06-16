from fastapi import APIRouter
from app.services.volume_estimator import estimate_ice_volume
from app.services.terrain_ice_evaluation import run_evaluation

router = APIRouter()


@router.post("/terrain-ice")
def compute_terrain_ice():
    return run_evaluation()


@router.post("/ice-volume")
def compute_ice_volume():
    return estimate_ice_volume()
