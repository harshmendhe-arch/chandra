import rasterio
import numpy as np

with rasterio.open(
    "data/raw/dem/LM7_final_adj_5mpp_slp.tif"
) as src:

    slope = src.read(1)
    profile = src.profile

landing_score = np.zeros_like(slope)

landing_score[slope < 5] = 100
landing_score[(slope >= 5) & (slope < 10)] = 80
landing_score[(slope >= 10) & (slope < 15)] = 50
landing_score[slope >= 15] = 0

landing_score = np.nan_to_num(
    landing_score,
    nan=255
)

profile.update(
    dtype=rasterio.uint8,
    nodata=255
)

with rasterio.open(
    "data/processed/landing_map.tif",
    "w",
    **profile
) as dst:

    dst.write(
        landing_score.astype(np.uint8),
        1
    )

print("landing_map.tif generated")