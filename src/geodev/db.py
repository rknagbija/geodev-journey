"""Read and write vector data in a PostGIS database."""

import os

import geopandas as gpd
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


def make_db_url(
    dbname: str = "nanumba",
    user: str = "postgres",
    host: str = "localhost",
    port: int = 5432,
) -> str:
    """Build a connection URL without a password.

    The password comes from pgpass.conf, so it never appears in code.
    """
    return f"postgresql+psycopg2://{user}@{host}:{port}/{dbname}"


def get_engine(url: str | None = None) -> Engine:
    """Create a database engine.

    Uses, in this order: the given URL, the GEODEV_DB_URL environment variable,
    or the default local database.
    """
    return create_engine(url or os.environ.get("GEODEV_DB_URL", make_db_url()))


def read_layer(sql: str, engine: Engine, geom_col: str = "geom") -> gpd.GeoDataFrame:
    """Run a SQL query and return the result as a GeoDataFrame."""
    return gpd.read_postgis(sql, engine, geom_col=geom_col)


def write_layer(
    gdf: gpd.GeoDataFrame, table: str, engine: Engine, if_exists: str = "replace"
) -> None:
    """Write a GeoDataFrame to a PostGIS table (replaced by default)."""
    if gdf.crs is None:
        raise ValueError("The GeoDataFrame has no CRS; PostGIS needs one to store the SRID.")
    gdf.to_postgis(table, engine, if_exists=if_exists, index=False)
