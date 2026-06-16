import numpy as np

def detect_ice(
    cpr,
    dop
):

    ice_mask = (
        (cpr > 1.0) &
        (dop < 0.13)
    )

    return ice_mask.astype(
        np.uint8
    )