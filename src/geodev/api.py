"""A small web API serving NDVI statistics per grid cell from PostGIS."""

from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from geodev.db import get_engine

app = FastAPI(
    title="geodev API",
    description="NDVI statistics per grid cell for Nanumba South, served from PostGIS.",
    version="0.7.0.dev0",
)


@lru_cache
def _engine() -> Engine:
    """Create the database engine once and reuse it for every request."""
    return get_engine()


def get_connection() -> Iterator[Connection]:
    """Open a database connection for one request, and close it afterwards."""
    with _engine().connect() as connection:
        yield connection


DbConnection = Annotated[Connection, Depends(get_connection)]


def _cell(row) -> dict:
    """Turn a database row into the JSON answer for one cell."""
    value, coverage = row["value_mean"], row["coverage_pct"]
    return {
        "cell_id": row["cell_id"],
        "ndvi_mean": round(value, 3) if value is not None else None,
        "coverage_pct": round(coverage, 1) if coverage is not None else None,
    }


@app.get("/")
def root() -> dict:
    """Say what this API offers."""
    return {
        "name": "geodev API",
        "docs": "/docs",
        "endpoints": ["/stats", "/cells", "/cells/{cell_id}"],
    }


@app.get("/stats")
def stats(conn: DbConnection) -> dict:
    """NDVI summary for the whole district."""
    row = (
        conn.execute(
            text(
                "SELECT count(*) AS cells, avg(value_mean) AS mean, "
                "min(value_mean) AS min, max(value_mean) AS max "
                "FROM grid WHERE value_mean IS NOT NULL"
            )
        )
        .mappings()
        .one()
    )
    return {
        "cells": row["cells"],
        "ndvi_mean": round(row["mean"], 3),
        "ndvi_min": round(row["min"], 3),
        "ndvi_max": round(row["max"], 3),
    }


@app.get("/cells")
def list_cells(
    conn: DbConnection,
    min_ndvi: Annotated[float | None, Query(ge=-1, le=1)] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[dict]:
    """Cells sorted from greenest to driest, optionally only those above min_ndvi."""
    sql = "SELECT cell_id, value_mean, coverage_pct FROM grid WHERE value_mean IS NOT NULL"
    params: dict = {"limit": limit}
    if min_ndvi is not None:
        sql += " AND value_mean >= :min_ndvi"
        params["min_ndvi"] = min_ndvi
    sql += " ORDER BY value_mean DESC LIMIT :limit"
    rows = conn.execute(text(sql), params).mappings().all()
    return [_cell(row) for row in rows]


@app.get("/cells/{cell_id}")
def get_cell(cell_id: int, conn: DbConnection) -> dict:
    """The NDVI statistics for one cell, or 404 if it doesn't exist."""
    row = (
        conn.execute(
            text("SELECT cell_id, value_mean, coverage_pct FROM grid WHERE cell_id = :cell_id"),
            {"cell_id": cell_id},
        )
        .mappings()
        .first()
    )
    if row is None:
        raise HTTPException(status_code=404, detail=f"Cell {cell_id} not found")
    return _cell(row)
