import numpy as np

def compute_energy_cost(slope, distance, terrain_risk):
    """
    Higher slope + risk = higher energy consumption
    """
    base_cost = distance * 1.0
    slope_factor = slope * 2.5
    risk_factor = terrain_risk * 3.0

    return base_cost + slope_factor + risk_factor


def cost_map_from_terrain(terrain_df, grid_shape):
    cost_map = np.zeros(grid_shape)

    for _, row in terrain_df.iterrows():
        x, y = int(row["x_coord"]), int(row["y_coord"])
        cost_map[x, y] = compute_energy_cost(
            row["slope"],
            1,
            row["rock_density"] + row["crater_density"]
        )

    return cost_map