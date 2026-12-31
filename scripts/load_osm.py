"""Day 23: download OpenStreetMap features for Nanumba South and load them into PostGIS.

Data (c) OpenStreetMap contributors, available under the Open Database License (ODbL).
"""

import geopandas as gpd
import osmnx as ox

from geodev.db import get_engine, write_layer

BOUNDARY = "data/Nanumbasouth/Nanumba_South_boundary_GEE.geojson"
UTM = 32630

# What to download: table name -> OSM tags
LAYERS = {
    "osm_places": {"place": ["city", "town", "village", "hamlet"]},
    "osm_roads": {"highway": ["trunk", "primary", "secondary", "tertiary"]},
    "osm_water": {"natural": "water", "waterway": ["river", "stream"]},
}
KEEP = ["name", "place", "highway", "natural", "waterway", "geometry"]

boundary = gpd.read_file(BOUNDARY).to_crs(UTM)
# The detailed boundary has too many points for the Overpass server (error 413), so send a
# simplified outline, enlarged by 500 m, and clip the results to the real boundary afterwards.
outline = boundary.geometry.union_all().buffer(500).simplify(250)
polygon = gpd.GeoSeries([outline], crs=UTM).to_crs(4326).iloc[0]
engine = get_engine()

for table, tags in LAYERS.items():
    try:
        gdf = ox.features_from_polygon(polygon, tags=tags)
    except ox._errors.InsufficientResponseError:
        print(f"{table}: nothing found in OpenStreetMap")
        continue
    gdf = gdf.reset_index(drop=True)
    gdf = gdf[[c for c in KEEP if c in gdf.columns]].to_crs(UTM)
    gdf = gpd.clip(gdf, boundary)
    write_layer(gdf, table, engine)
    types = ", ".join(sorted(gdf.geom_type.unique()))
    print(f"{table}: {len(gdf)} features ({types})")
