import joblib
import numpy as np

MODEL_PATH = "ai_models/models/xgb_model.pkl"

class AIService:
    def __init__(self):
        bundle = joblib.load(MODEL_PATH)
        self.model = bundle["model"]
        self.scaler = bundle["scaler"]

    def predict(self, data):
        X = self.scaler.transform([data])
        prob = self.model.predict_proba(X)[0][1]

        return {
            "ice_probability": float(prob),
            "risk_level": "HIGH" if prob > 0.7 else "LOW"
        }