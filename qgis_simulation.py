"""
Lunar Ice Explorer - QGIS Simulation Script
============================================
Run this script inside QGIS Python Console or via:
  qgis --code qgis_simulation.py

Loads all processed lunar data layers into QGIS with styling,
creates a project file, and simulates rover path visualization.

Usage:
  1. Open QGIS
  2. Run this script in the Python Console
  OR
  qgis --project gis/qgis_projects/lunar_simulation.qgz --code qgis_simulation.py
"""

import os
import sys
import json
from pathlib import Path

from qgis.core import (
    QgsProject,
    QgsRasterLayer,
    QgsVectorLayer,
    QgsCoordinateReferenceSystem,
    QgsGraduatedSymbolRenderer,
    QgsColorRampShader,
    QgsRasterShader,
    QgsSingleBandPseudoColorRenderer,
    QgsRendererRange,
    QgsLineSymbol,
    QgsMarkerSymbol,
    QgsGradientColorRamp,
)
from qgis.PyQt.QtGui import QColor, QFont
from qgis.PyQt.QtCore import Qt

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
RAW_DIR = DATA_ROOT = DATA_DIR / "raw"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
GIS_DIR = PROJECT_ROOT / "gis"
QGIS_PROJECTS_DIR = GIS_DIR / "qgis_projects"
QGIS_PROJECTS_DIR.mkdir(parents=True, exist_ok=True)

QGIS_PROJECT_FILE = QGIS_PROJECTS_DIR / "lunar_simulation.qgz"

project = QgsProject.instance()
project.clear()
project.setTitle("Lunar Ice Explorer - South Pole Simulation")
project.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))

layer_group = project.layerTreeRoot()


def make_group(name, parent=None):
    if parent is None:
        parent = layer_group
    return parent.insertGroup(0, name)


# ─────────────────────────────────────────────────
# 1. BASE TERRAIN LAYERS
# ─────────────────────────────────────────────────
terrain_group = make_group("Terrain Analysis")

slope_path = PROCESSED_DIR / "slope_map.tif"
if slope_path.exists():
    layer = QgsRasterLayer(str(slope_path), "Slope Map")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        lst = [
            QgsColorRampShader.ColorRampItem(0, QColor("#2b83ba"), "0°"),
            QgsColorRampShader.ColorRampItem(5, QColor("#abdda4"), "5°"),
            QgsColorRampShader.ColorRampItem(10, QColor("#ffffbf"), "10°"),
            QgsColorRampShader.ColorRampItem(20, QColor("#fdae61"), "20°"),
            QgsColorRampShader.ColorRampItem(35, QColor("#d7191c"), "35°+"),
        ]
        fcn.setColorRampItemList(lst)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.8)
        QgsProject.instance().addMapLayer(layer, False)
        terrain_group.addLayer(layer)

hazard_path = PROCESSED_DIR / "hazard_map.tif"
if hazard_path.exists():
    layer = QgsRasterLayer(str(hazard_path), "Hazard Map")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        lst = [
            QgsColorRampShader.ColorRampItem(0, QColor("#1a9641"), "Safe (0)"),
            QgsColorRampShader.ColorRampItem(1, QColor("#a6d96a"), "Low (1)"),
            QgsColorRampShader.ColorRampItem(2, QColor("#ffffbf"), "Moderate (2)"),
            QgsColorRampShader.ColorRampItem(3, QColor("#fdae61"), "High (3)"),
            QgsColorRampShader.ColorRampItem(4, QColor("#d7191c"), "Extreme (4)"),
        ]
        fcn.setColorRampItemList(lst)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.7)
        QgsProject.instance().addMapLayer(layer, False)
        terrain_group.addLayer(layer)

landing_path = PROCESSED_DIR / "landing_map.tif"
if landing_path.exists():
    layer = QgsRasterLayer(str(landing_path), "Landing Suitability")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        lst = [
            QgsColorRampShader.ColorRampItem(0, QColor("#d73027"), "Unsuitable"),
            QgsColorRampShader.ColorRampItem(50, QColor("#fee090"), "Marginal"),
            QgsColorRampShader.ColorRampItem(80, QColor("#e0f3f8"), "Good"),
            QgsColorRampShader.ColorRampItem(100, QColor("#4575b4"), "Excellent"),
        ]
        fcn.setColorRampItemList(lst)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.75)
        QgsProject.instance().addMapLayer(layer, False)
        terrain_group.addLayer(layer)

# ─────────────────────────────────────────────────
# 2. PSR & CRATER LAYERS
# ─────────────────────────────────────────────────
psr_group = make_group("PSR & Craters")

psr_path = PROCESSED_DIR / "psr_map.tif"
if psr_path.exists():
    layer = QgsRasterLayer(str(psr_path), "Permanently Shadowed Regions")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        lst = [
            QgsColorRampShader.ColorRampItem(0, QColor(0, 0, 0, 0), "Illuminated"),
            QgsColorRampShader.ColorRampItem(1, QColor("#2c2c54"), "Shadowed"),
        ]
        fcn.setColorRampItemList(lst)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.6)
        QgsProject.instance().addMapLayer(layer, False)
        psr_group.addLayer(layer)

ds_path = PROCESSED_DIR / "doubly_shadowed_craters.tif"
if ds_path.exists():
    layer = QgsRasterLayer(str(ds_path), "Doubly-Shadowed Craters")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        lst = [
            QgsColorRampShader.ColorRampItem(0, QColor(0, 0, 0, 0), "None"),
            QgsColorRampShader.ColorRampItem(1, QColor("#ff6b6b"), "Doubly-Shadowed"),
        ]
        fcn.setColorRampItemList(lst)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.8)
        QgsProject.instance().addMapLayer(layer, False)
        psr_group.addLayer(layer)

crater_path = PROCESSED_DIR / "craters.tif"
if crater_path.exists():
    layer = QgsRasterLayer(str(crater_path), "Crater Map")
    if layer.isValid():
        layer.setRenderer(
            QgsSingleBandPseudoColorRenderer(
                layer.dataProvider(), 1, QgsRasterShader()
            )
        )
        layer.renderer().shader().rasterShaderFunction().setColorRampType(
            QgsColorRampShader.Discrete
        )
        layer.setOpacity(0.5)
        QgsProject.instance().addMapLayer(layer, False)
        psr_group.addLayer(layer)

# ─────────────────────────────────────────────────
# 3. ICE DETECTION LAYERS
# ─────────────────────────────────────────────────
ice_group = make_group("Ice Detection")

cpr_path = PROCESSED_DIR / "cpr_map.tif"
if cpr_path.exists():
    layer = QgsRasterLayer(str(cpr_path), "CPR Map")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        ramp = QgsGradientColorRamp(QColor("#2c3e50"), QColor("#e74c3c"))
        fcn.setColorRamp(ramp)
        fcn.setMinimumValue(0.0)
        fcn.setMaximumValue(2.0)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.8)
        QgsProject.instance().addMapLayer(layer, False)
        ice_group.addLayer(layer)

dop_path = PROCESSED_DIR / "dop_map.tif"
if dop_path.exists():
    layer = QgsRasterLayer(str(dop_path), "DOP Map")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        ramp = QgsGradientColorRamp(QColor("#f7f7f7"), QColor("#0571b0"))
        fcn.setColorRamp(ramp)
        fcn.setMinimumValue(0.0)
        fcn.setMaximumValue(1.0)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.8)
        QgsProject.instance().addMapLayer(layer, False)
        ice_group.addLayer(layer)

ice_map_path = PROCESSED_DIR / "ice_detection.tif"
if ice_map_path.exists():
    layer = QgsRasterLayer(str(ice_map_path), "Ice Detection Mask")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Discrete)
        lst = [
            QgsColorRampShader.ColorRampItem(0, QColor(0, 0, 0, 0), "No Ice"),
            QgsColorRampShader.ColorRampItem(1, QColor("#00b894"), "Ice Detected"),
        ]
        fcn.setColorRampItemList(lst)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.7)
        QgsProject.instance().addMapLayer(layer, False)
        ice_group.addLayer(layer)

ice_prob_path = PROCESSED_DIR / "ice_probability.tif"
if ice_prob_path.exists():
    layer = QgsRasterLayer(str(ice_prob_path), "Ice Probability")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        ramp = QgsGradientColorRamp(QColor("#fef0d9"), QColor("#b30000"))
        fcn.setColorRamp(ramp)
        fcn.setMinimumValue(0.0)
        fcn.setMaximumValue(1.0)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.75)
        QgsProject.instance().addMapLayer(layer, False)
        ice_group.addLayer(layer)

# ─────────────────────────────────────────────────
# 4. COMPOSITE & SOLAR LAYERS
# ─────────────────────────────────────────────────
composite_group = make_group("Composite & Solar")

terrain_ice_path = PROCESSED_DIR / "terrain_ice_score.tif"
if terrain_ice_path.exists():
    layer = QgsRasterLayer(str(terrain_ice_path), "Terrain-Ice Composite Score")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        ramp = QgsGradientColorRamp(QColor("#d73027"), QColor("#1a9850"))
        fcn.setColorRamp(ramp)
        fcn.setMinimumValue(0.0)
        fcn.setMaximumValue(1.0)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.7)
        QgsProject.instance().addMapLayer(layer, False)
        composite_group.addLayer(layer)

solar_path = PROCESSED_DIR / "solar_access.tif"
if solar_path.exists():
    layer = QgsRasterLayer(str(solar_path), "Solar Access")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        ramp = QgsGradientColorRamp(QColor("#ffffcc"), QColor("#800026"))
        fcn.setColorRamp(ramp)
        fcn.setMinimumValue(0.0)
        fcn.setMaximumValue(1.0)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.7)
        QgsProject.instance().addMapLayer(layer, False)
        composite_group.addLayer(layer)

# ─────────────────────────────────────────────────
# 5. VECTOR LAYERS (Shapefiles & GeoJSON)
# ─────────────────────────────────────────────────
vector_group = make_group("Vector Data")

rover_path = OUTPUTS_DIR / "rover_paths/optimal_path.geojson"
if rover_path.exists():
    layer = QgsVectorLayer(str(rover_path), "Optimal Rover Path", "GeoJSON")
    if layer.isValid():
        symbol = QgsLineSymbol.createSimple(
            {
                "color": "#e74c3c",
                "width": "2",
                "pen_style": "solid",
            }
        )
        layer.renderer().setSymbol(symbol)
        QgsProject.instance().addMapLayer(layer, False)
        vector_group.addLayer(layer)

terrain_shp = GIS_DIR / "shapefiles/terrain.shp"
if terrain_shp.exists():
    layer = QgsVectorLayer(str(terrain_shp), "Terrain Points", "ogr")
    if layer.isValid():
        symbol = QgsMarkerSymbol.createSimple({"color": "#f39c12", "size": "2"})
        layer.renderer().setSymbol(symbol)
        QgsProject.instance().addMapLayer(layer, False)
        vector_group.addLayer(layer)

hazards_shp = GIS_DIR / "shapefiles/hazards.shp"
if hazards_shp.exists():
    layer = QgsVectorLayer(str(hazards_shp), "Hazard Zones", "ogr")
    if layer.isValid():
        ranges = []
        for risk, color, label in [
            (0.5, "#f1c40f", "Low"),
            (0.7, "#e67e22", "Medium"),
            (0.9, "#e74c3c", "High"),
        ]:
            sym = QgsMarkerSymbol.createSimple({"color": color, "size": "4"})
            ranges.append(QgsRendererRange(risk, 1.0, sym, label))
        renderer = QgsGraduatedSymbolRenderer("risk", ranges)
        layer.setRenderer(renderer)
        QgsProject.instance().addMapLayer(layer, False)
        vector_group.addLayer(layer)

landing_shp = GIS_DIR / "shapefiles/landing_zones.shp"
if landing_shp.exists():
    layer = QgsVectorLayer(str(landing_shp), "Landing Zones", "ogr")
    if layer.isValid():
        ranges = []
        for score, color, label in [
            (0.6, "#f1c40f", "Fair"),
            (0.8, "#2ecc71", "Good"),
            (0.9, "#27ae60", "Excellent"),
        ]:
            sym = QgsMarkerSymbol.createSimple(
                {"color": color, "size": "6", "shape": "star"}
            )
            ranges.append(QgsRendererRange(score, 1.0, sym, label))
        renderer = QgsGraduatedSymbolRenderer("score", ranges)
        layer.setRenderer(renderer)
        QgsProject.instance().addMapLayer(layer, False)
        vector_group.addLayer(layer)

# ─────────────────────────────────────────────────
# 6. GEOJSON LAYERS
# ─────────────────────────────────────────────────
geojson_files = {
    "Risk Layer": "risk_layer.geojson",
    "Energy Layer": "energy_layer.geojson",
    "Ice Probability Layer": "ice_probability.geojson",
}

for name, filename in geojson_files.items():
    path = GIS_DIR / "layers" / filename
    if path.exists():
        layer = QgsVectorLayer(str(path), name, "GeoJSON")
        if layer.isValid():
            symbol = QgsMarkerSymbol.createSimple({"color": "#3498db", "size": "3"})
            layer.renderer().setSymbol(symbol)
            QgsProject.instance().addMapLayer(layer, False)
            vector_group.addLayer(layer)

# ─────────────────────────────────────────────────
# 7. DEM RAW REFERENCE
# ─────────────────────────────────────────────────
dem_ref_path = RAW_DIR / "dem/LM7_final_adj_5mpp_surf.tif"
if dem_ref_path.exists():
    layer = QgsRasterLayer(str(dem_ref_path), "DEM (Raw Reference)")
    if layer.isValid():
        fcn = QgsColorRampShader()
        fcn.setColorRampType(QgsColorRampShader.Interpolated)
        ramp = QgsGradientColorRamp(QColor("#f7f7f7"), QColor("#252525"))
        fcn.setColorRamp(ramp)
        shader = QgsRasterShader()
        shader.setRasterShaderFunction(fcn)
        renderer = QgsSingleBandPseudoColorRenderer(layer.dataProvider(), 1, shader)
        layer.setRenderer(renderer)
        layer.setOpacity(0.6)
        QgsProject.instance().addMapLayer(layer, False)
        layer_group.insertLayer(0, layer)

# ─────────────────────────────────────────────────
# SAVE PROJECT
# ─────────────────────────────────────────────────
project.write(str(QGIS_PROJECT_FILE))
print(f"QGIS project saved: {QGIS_PROJECT_FILE}")
print("All lunar data layers loaded successfully.")
print(f"Total layers: {len(project.mapLayers())}")

# ─────────────────────────────────────────────────
# SIMULATION: Simulated Rover Path Animation
# ─────────────────────────────────────────────────
def simulate_rover_traverse(
    steps=50,
    layer_name="Rover Traverse Simulation",
):
    if not rover_path.exists():
        print(f"Rover path not found: {rover_path}")
        return

    import random

    with open(rover_path) as f:
        data = json.load(f)

    features = data.get("features", [])
    if not features:
        print("No features in rover path.")
        return

    coords = features[0]["geometry"]["coordinates"]
    if len(coords) < 2:
        print("Not enough waypoints.")
        return

    sim_layer = QgsVectorLayer(
        "LineString?crs=EPSG:4326", layer_name, "memory"
    )
    sim_layer.renderer().setSymbol(
        QgsLineSymbol.createSimple({"color": "#f1c40f", "width": "3"})
    )
    QgsProject.instance().addMapLayer(sim_layer, False)
    vector_group.addLayer(sim_layer)

    import time
    from qgis.core import QgsFeature, QgsGeometry, QgsPointXY

    pr = sim_layer.dataProvider()
    total = len(coords)

    for i in range(1, min(steps + 1, total)):
        segment = coords[: i + 1]
        line = QgsGeometry.fromPolylineXY(
            [QgsPointXY(x, y) for x, y in segment]
        )
        feat = QgsFeature()
        feat.setGeometry(line)
        pr.truncate()
        pr.addFeature(feat)
        sim_layer.updateExtents()
        sim_layer.triggerRepaint()

        elapsed = (i / total) * 100
        print(f"Simulation: {elapsed:.0f}% complete ({i}/{total} waypoints)")

    print(f"Rover traverse simulation complete: {len(coords)} waypoints.")


print("\n--- Running rover traverse simulation ---")
simulate_rover_traverse(steps=50)
