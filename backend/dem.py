import rasterio
import matplotlib.pyplot as plt

dem = rasterio.open(
    "data/raw/dem/LM7_final_adj_5mpp_surf.tif"
)

arr = dem.read(1)

plt.imshow(arr)
plt.colorbar()
plt.title("Lunar DEM")
plt.show()