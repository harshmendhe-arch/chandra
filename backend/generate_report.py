import rasterio
import numpy as np

with rasterio.open(
    "data/processed/slope_map.tif"
) as src:

    slope = src.read(1)

report = f"""
LUNAR TERRAIN REPORT

Mean Slope : {np.nanmean(slope):.2f}
Maximum Slope : {np.nanmax(slope):.2f}
Minimum Slope : {np.nanmin(slope):.2f}

"""

with open(
    "outputs/reports/terrain_report.txt",
    "w"
) as f:

    f.write(report)

print("Report generated")