from fastapi import APIRouter

router = APIRouter()

@router.post("/ice")
def predict_ice(data: dict):
    return {
        "ice_probability": 0.82,
        "risk": "HIGH"
    }