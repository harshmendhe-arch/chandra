import rasterio
import numpy as np

def read_raster(filepath):

    with rasterio.open(filepath) as src:

        data = src.read(1)

        profile = src.profile

    return data, profile


def save_raster(
    output_path,
    data,
    profile
):

    profile.update(
        dtype=rasterio.float32,
        count=1
    )

    with rasterio.open(
        output_path,
        "w",
        **profile
    ) as dst:

        dst.write(
            data.astype(np.float32),
            1
        )


def normalize_raster(data):

    return (
        data - np.nanmin(data)
    ) / (
        np.nanmax(data)
        - np.nanmin(data)
        + 1e-6
    )