"""Tests for the web API, with a small in-memory SQLite database instead of PostGIS."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool

from geodev.api import app, get_connection


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    with engine.begin() as conn:
        conn.execute(
            text("CREATE TABLE grid (cell_id INTEGER, value_mean REAL, coverage_pct REAL)")
        )
        conn.execute(text("INSERT INTO grid VALUES (1, 0.2, 100), (2, 0.5, 100), (3, NULL, 0)"))

    def test_connection():
        with engine.connect() as conn:
            yield conn

    app.dependency_overrides[get_connection] = test_connection
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_root_lists_endpoints(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "/cells" in response.json()["endpoints"]


def test_stats_ignores_cells_without_data(client):
    body = client.get("/stats").json()
    assert body["cells"] == 2
    assert body["ndvi_mean"] == pytest.approx(0.35)


def test_cells_sorted_greenest_first(client):
    cells = client.get("/cells").json()
    assert [c["cell_id"] for c in cells] == [2, 1]


def test_cells_filter_by_min_ndvi(client):
    cells = client.get("/cells", params={"min_ndvi": 0.4}).json()
    assert [c["cell_id"] for c in cells] == [2]


def test_get_one_cell(client):
    assert client.get("/cells/2").json() == {"cell_id": 2, "ndvi_mean": 0.5, "coverage_pct": 100.0}


def test_unknown_cell_is_404(client):
    response = client.get("/cells/99")
    assert response.status_code == 404
    assert response.json()["detail"] == "Cell 99 not found"


def test_invalid_ndvi_is_rejected(client):
    assert client.get("/cells", params={"min_ndvi": 5}).status_code == 422
