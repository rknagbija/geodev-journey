"""Day 22: move data between Python (geopandas) and PostGIS in both directions."""

import geopandas as gpd
import pandas as pd

from geodev.db import get_engine, read_layer, write_layer

engine = get_engine()

# 1. SQL query -> GeoDataFrame
greenest = read_layer(
    "SELECT cell_id, value_mean, geom FROM grid "
    "WHERE value_mean IS NOT NULL ORDER BY value_mean DESC LIMIT 5",
    engine,
)
print("1. Five greenest cells, from PostGIS into geopandas:")
print(greenest[["cell_id", "value_mean"]].round(3).to_string(index=False))
print(f"   CRS: {greenest.crs}")

# 2. Whole grid -> new column computed in Python -> back into PostGIS
grid = read_layer("SELECT * FROM grid", engine)
grid["ndvi_class"] = pd.cut(
    grid["value_mean"],
    bins=[-1, 0.2, 0.4, 1.01],
    labels=["1 low", "2 medium", "3 high"],
    right=False,
).astype(str)
write_layer(grid, "grid_classes", engine)
print(f"\n2. Wrote {len(grid)} cells with a new ndvi_class column to table grid_classes")

# 3. Check the new table with SQL (a plain table, so pandas is enough)
counts = pd.read_sql(
    "SELECT ndvi_class, count(*) AS cells FROM grid_classes "
    "GROUP BY ndvi_class ORDER BY ndvi_class",
    engine,
)
print("\n3. Cells per class, counted by PostGIS:")
print(counts.to_string(index=False))

# 4. File -> GeoDataFrame -> PostGIS
boundary = gpd.read_file("data/Nanumbasouth/Nanumba_South_boundary_GEE.geojson").to_crs(32630)
write_layer(boundary, "boundary_py", engine)
area = pd.read_sql(
    "SELECT round((ST_Area(geometry) / 1e6)::numeric, 2) AS area_km2 FROM boundary_py",
    engine,
)
print(
    f"\n4. Boundary written from Python; area computed by PostGIS: {area['area_km2'].iloc[0]} km2"
)
