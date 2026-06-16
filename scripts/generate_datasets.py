# scripts/generate_datasets.py

import pandas as pd
import numpy as np

n = 1000

df = pd.DataFrame({
    "temperature": np.random.uniform(-60, 0, n),
    "reflectance": np.random.uniform(0.1, 1.0, n),
    "humidity": np.random.uniform(0.0, 1.0, n),
    "radiation": np.random.uniform(0.0, 1.0, n),
})

df["ice_present"] = (
    (df["temperature"] < -40).astype(int) &
    (df["reflectance"] > 0.6)
).astype(int)

df.to_csv("data/ice_data.csv", index=False)

print("Dataset generated successfully!")