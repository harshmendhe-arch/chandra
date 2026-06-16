import numpy as np

def calculate_cpr(
    same_sense,
    opposite_sense
):

    cpr = same_sense / (
        opposite_sense + 1e-6
    )

    return cpr