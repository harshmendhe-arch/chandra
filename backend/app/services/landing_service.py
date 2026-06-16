import rasterio
import numpy as np

from app.config import (
    SLOPE_MAP,
    LANDING_MAP
)

def generate_landing_map():

    with rasterio.open(
        SLOPE_MAP
    ) as src:

        slope = src.read(1)
        profile = src.profile

    landing = np.zeros_like(slope)

    landing[slope < 5] = 100
    landing[(slope >= 5) & (slope < 10)] = 80
    landing[(slope >= 10) & (slope < 15)] = 50

    with rasterio.open(
        LANDING_MAP,
        "w",
        **profile
    ) as dst:

        dst.write(
            landing.astype(np.float32),
            1
        )

    return LANDING_MAP