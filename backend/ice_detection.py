import numpy as np

def calculate_cpr(sc, oc):
    """
    Circular Polarization Ratio
    CPR = Same Sense / Opposite Sense
    """
    return sc / (oc + 1e-6)


def calculate_dop(hh, hv, vh, vv):
    """
    Degree of Polarization
    Placeholder implementation
    """

    numerator = np.sqrt(
        (hh - vv) ** 2 +
        (hv + vh) ** 2
    )

    denominator = hh + hv + vh + vv + 1e-6

    return numerator / denominator


def generate_ice_probability(cpr, dop):
    """
    Ice Detection Rule
    CPR > 1
    DOP < 0.13
    """

    ice_mask = (cpr > 1.0) & (dop < 0.13)

    return ice_mask.astype(np.uint8)