from pathlib import Path
import numpy as np
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

# --------------------
# Create sample dataset
# --------------------

data = pd.DataFrame({
    "cpr": np.random.uniform(0, 2, 1000),
    "dop": np.random.uniform(0, 1, 1000),
    "slope": np.random.uniform(0, 30, 1000),
    "roughness": np.random.uniform(0, 10, 1000)
})

data["ice"] = (
    (data["cpr"] > 1.0) &
    (data["dop"] < 0.13)
).astype(int)

X = data[[
    "cpr",
    "dop",
    "slope",
    "roughness"
]]

y = data["ice"]

# --------------------
# Train Random Forest
# --------------------

rf = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

rf.fit(X, y)

# --------------------
# Train XGBoost
# --------------------

xgb = XGBClassifier(
    n_estimators=100,
    max_depth=5,
    learning_rate=0.1,
    eval_metric="logloss"
)

xgb.fit(X, y)

# --------------------
# Save models
# --------------------

MODEL_DIR = Path(
    r"E:\lunar\backend\app\models"
)

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True
)

joblib.dump(
    rf,
    MODEL_DIR / "random_forest.pkl"
)

joblib.dump(
    xgb,
    MODEL_DIR / "xgboost.pkl"
)

print("Random Forest saved")
print("XGBoost saved")
print("Location:", MODEL_DIR)