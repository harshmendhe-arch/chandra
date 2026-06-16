import rasterio
import numpy as np

slope_file = "data/raw/dem/LM7_final_adj_5mpp_slp.tif"

with rasterio.open(slope_file) as src:
    slope = src.read(1)
    profile = src.profile

hazard = np.zeros_like(slope)

hazard[slope > 10] = 1
hazard[slope > 15] = 2
hazard[slope > 20] = 3
hazard[slope > 25] = 4

hazard = np.nan_to_num(
    hazard,
    nan=255
)

profile.update(
    dtype=rasterio.uint8,
    nodata=255
)

with rasterio.open(
    "data/processed/hazard_map.tif",
    "w",
    **profile
) as dst:
    dst.write(
        hazard.astype(np.uint8),
        1
    )

print("hazard_map.tif generated")