"""Download OpenStreetMap buildings for Nanumba South into PostGIS.

Data (c) OpenStreetMap contributors, available under the Open Database License (ODbL).
"""

import geopandas as gpd
import osmnx as ox

from geodev.db import get_engine, write_layer

BOUNDARY = "data/Nanumbasouth/Nanumba_South_boundary_GEE.geojson"
UTM = 32630

boundary = gpd.read_file(BOUNDARY).to_crs(UTM)
# Simplified, enlarged outline for the Overpass server (see load_osm.py)
outline = boundary.geometry.union_all().buffer(500).simplify(250)
polygon = gpd.GeoSeries([outline], crs=UTM).to_crs(4326).iloc[0]

try:
    buildings = ox.features_from_polygon(polygon, tags={"building": True})
except ox._errors.InsufficientResponseError:
    raise SystemExit("No buildings found in OpenStreetMap for this area.") from None

buildings = buildings.reset_index(drop=True)
buildings = buildings[buildings.geom_type.isin(["Polygon", "MultiPolygon"])]
buildings = buildings[["building", "geometry"]].to_crs(UTM)
buildings = gpd.clip(buildings, boundary)
buildings["area_m2"] = buildings.area.round(1)

write_layer(buildings, "osm_buildings", get_engine())
print(f"osm_buildings: {len(buildings)} buildings")
print(f"Median footprint: {buildings['area_m2'].median():.0f} m2")
