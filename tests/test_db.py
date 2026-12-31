"""Tests for the PostGIS helpers."""

import os

import geopandas as gpd
import pytest
from shapely.geometry import box

from geodev.db import make_db_url

needs_db = pytest.mark.skipif(
    "GEODEV_DB_URL" not in os.environ, reason="needs a PostGIS database (set GEODEV_DB_URL)"
)


def test_make_db_url_has_no_password():
    assert make_db_url() == "postgresql+psycopg2://postgres@localhost:5432/nanumba"


def test_write_layer_refuses_data_without_crs():
    from geodev.db import write_layer

    gdf = gpd.GeoDataFrame({"id": [1]}, geometry=[box(0, 0, 1, 1)])
    with pytest.raises(ValueError, match="no CRS"):
        write_layer(gdf, "never_written", engine=None)


@needs_db
def test_roundtrip_through_postgis():
    from sqlalchemy import text

    from geodev.db import get_engine, read_layer, write_layer

    engine = get_engine()
    gdf = gpd.GeoDataFrame(
        {"cell_id": [1, 2], "value": [0.25, 0.5]},
        geometry=[box(0, 0, 100, 100), box(100, 0, 200, 100)],
        crs="EPSG:32630",
    )
    try:
        write_layer(gdf, "test_roundtrip", engine)
        back = read_layer(
            "SELECT * FROM test_roundtrip ORDER BY cell_id", engine, geom_col="geometry"
        )
        assert list(back["cell_id"]) == [1, 2]
        assert back.crs.to_epsg() == 32630
        assert back.geometry.area.sum() == pytest.approx(20000)
    finally:
        with engine.begin() as conn:
            conn.execute(text("DROP TABLE IF EXISTS test_roundtrip"))
