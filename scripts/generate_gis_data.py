import numpy as np
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
import rasterio
from rasterio.transform import from_origin

# ---------------------------
# 1. TERRAIN SHAPEFILE
# ---------------------------
terrain_data = []

for i in range(50):
    terrain_data.append({
        "id": i,
        "slope": np.random.uniform(0, 1),
        "rock_density": np.random.uniform(0, 1),
        "crater_density": np.random.uniform(0, 1),
        "geometry": Point(np.random.randint(0, 100), np.random.randint(0, 100))
    })

terrain_gdf = gpd.GeoDataFrame(terrain_data, crs="EPSG:4326")
terrain_gdf.to_file("gis/shapefiles/terrain.shp")

# ---------------------------
# 2. HAZARDS SHAPEFILE
# ---------------------------
hazards_data = []

for i in range(20):
    hazards_data.append({
        "risk": np.random.uniform(0.5, 1.0),
        "geometry": Point(np.random.randint(0, 100), np.random.randint(0, 100))
    })

hazards_gdf = gpd.GeoDataFrame(hazards_data, crs="EPSG:4326")
hazards_gdf.to_file("gis/shapefiles/hazards.shp")

# ---------------------------
# 3. LANDING ZONES
# ---------------------------
landing_data = []

for i in range(10):
    landing_data.append({
        "score": np.random.uniform(0.6, 1.0),
        "geometry": Point(np.random.randint(0, 100), np.random.randint(0, 100))
    })

landing_gdf = gpd.GeoDataFrame(landing_data, crs="EPSG:4326")
landing_gdf.to_file("gis/shapefiles/landing_zones.shp")

# ---------------------------
# 4. RASTER: ELEVATION (GeoTIFF)
# ---------------------------
width = height = 100
elevation = np.random.rand(width, height) * 1000

transform = from_origin(0, 100, 1, 1)

with rasterio.open(
    "gis/geotiffs/elevation.tif",
    "w",
    driver="GTiff",
    height=height,
    width=width,
    count=1,
    dtype=elevation.dtype,
    crs="EPSG:4326",
    transform=transform,
) as dst:
    dst.write(elevation, 1)

# ---------------------------
# 5. RASTER: RADAR OVERLAY
# ---------------------------
radar = np.random.rand(width, height)

with rasterio.open(
    "gis/geotiffs/radar_overlay.tif",
    "w",
    driver="GTiff",
    height=height,
    width=width,
    count=1,
    dtype=radar.dtype,
    crs="EPSG:4326",
    transform=transform,
) as dst:
    dst.write(radar, 1)

# ---------------------------
# 6. GEOJSON LAYERS
# ---------------------------
def save_geojson(name, data):
    gdf = gpd.GeoDataFrame(data, crs="EPSG:4326")
    gdf.to_file(name, driver="GeoJSON")

# Risk Layer
risk = [{
    "risk_score": np.random.uniform(0, 1),
    "geometry": Point(np.random.randint(0, 100), np.random.randint(0, 100))
} for _ in range(30)]

save_geojson("gis/layers/risk_layer.geojson", risk)

# Energy Layer
energy = [{
    "energy_cost": np.random.uniform(0, 1),
    "geometry": Point(np.random.randint(0, 100), np.random.randint(0, 100))
} for _ in range(30)]

save_geojson("gis/layers/energy_layer.geojson", energy)

# Ice Probability Layer
ice = [{
    "ice_prob": np.random.uniform(0, 1),
    "geometry": Point(np.random.randint(0, 100), np.random.randint(0, 100))
} for _ in range(30)]

save_geojson("gis/layers/ice_probability.geojson", ice)

print("GIS dataset generated successfully!")