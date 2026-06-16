import rasterio
import matplotlib.pyplot as plt

maps = [
    "slope_map.tif",
    "hazard_map.tif",
    "landing_map.tif"
]

for file in maps:

    with rasterio.open(
        f"data/processed/{file}"
    ) as src:

        img = src.read(1)

    plt.figure(figsize=(8,8))
    plt.imshow(img)
    plt.colorbar()

    plt.title(file)

    plt.savefig(
        f"outputs/visualizations/{file}.png",
        dpi=300
    )

    plt.close()

print("Maps exported")