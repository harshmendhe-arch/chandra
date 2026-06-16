import numpy as np
import rasterio

from app.config import (
    RAW_DEM,
    SLOPE_MAP
)

def generate_slope():

    with rasterio.open(RAW_DEM) as src:

        dem = src.read(1)
        profile = src.profile

        xres = src.transform.a
        yres = abs(src.transform.e)

    dz_dx = np.gradient(
        dem,
        axis=1
    ) / xres

    dz_dy = np.gradient(
        dem,
        axis=0
    ) / yres

    slope = np.degrees(
        np.arctan(
            np.sqrt(
                dz_dx**2 +
                dz_dy**2
            )
        )
    )

    profile.update(
        dtype=rasterio.float32
    )

    with rasterio.open(
        SLOPE_MAP,
        "w",
        **profile
    ) as dst:

        dst.write(
            slope.astype(np.float32),
            1
        )

    return SLOPE_MAP