import numpy as np

def landing_score(
    slope
):

    score = np.zeros_like(
        slope
    )

    score[slope < 5] = 100

    score[
        (slope >= 5) &
        (slope < 10)
    ] = 80

    score[
        (slope >= 10) &
        (slope < 15)
    ] = 50

    return score