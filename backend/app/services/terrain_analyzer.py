import numpy as np

def calculate_slope(
    dem,
    xres,
    yres
):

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

    return slope