import numpy as np
import rasterio
from pathlib import Path

# Project root
BASE_DIR = Path(__file__).resolve().parent.parent

dem_path = BASE_DIR / "data" / "raw" / "dem" / "LM7_final_adj_5mpp_surf.tif"
output_path = BASE_DIR / "data" / "processed" / "slope_map.tif"

print("Reading:", dem_path)

with rasterio.open(dem_path) as src:
    dem = src.read(1).astype(np.float32)
    profile = src.profile

    nodata = src.nodata
    if nodata is not None:
        dem[dem == nodata] = np.nan

    xres = src.transform.a
    yres = abs(src.transform.e)

# Calculate gradients
dz_dx = np.gradient(dem, axis=1) / xres
dz_dy = np.gradient(dem, axis=0) / yres

# Slope in degrees
slope = np.degrees(
    np.arctan(
        np.sqrt(dz_dx**2 + dz_dy**2)
    )
)

# Preserve nodata
slope[np.isnan(dem)] = np.nan

# Update profile
profile.update(
    dtype=rasterio.float32,
    count=1,
    nodata=np.nan
)

# Create processed folder if needed
output_path.parent.mkdir(parents=True, exist_ok=True)

with rasterio.open(output_path, "w", **profile) as dst:
    dst.write(slope.astype(np.float32), 1)

print(f"Slope map saved to: {output_path}")
print(f"Min slope: {np.nanmin(slope):.2f}°")
print(f"Max slope: {np.nanmax(slope):.2f}°")