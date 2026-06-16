import numpy as np

def calculate_dop(
    hh,
    hv,
    vh,
    vv
):

    numerator = np.sqrt(
        (hh - vv) ** 2 +
        (hv + vh) ** 2
    )

    denominator = (
        hh + hv + vh + vv + 1e-6
    )

    return numerator / denominator