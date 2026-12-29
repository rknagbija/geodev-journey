"""Tests for the normalized difference indices."""

import numpy as np
import rasterio
from rasterio.transform import from_origin

from geodev.indices import (
    calculate_ndvi,
    calculate_ndwi,
    index_from_file,
    index_from_file_windowed,
    normalized_difference,
)


def test_ndwi_water_is_positive():
    """Water: green 1000 > NIR 200, so NDWI = 800 / 1200 = 0.667."""
    green = np.array([[1000]], dtype="uint16")
    nir = np.array([[200]], dtype="uint16")
    assert np.isclose(calculate_ndwi(green, nir)[0, 0], 800 / 1200)


def test_ndwi_vegetation_is_negative():
    """Vegetation: NIR 3000 > green 800, so NDWI = -2200 / 3800, which is negative."""
    green = np.array([[800]], dtype="uint16")
    nir = np.array([[3000]], dtype="uint16")
    assert np.isclose(calculate_ndwi(green, nir)[0, 0], -2200 / 3800)


def test_ndvi_uses_normalized_difference():
    """NDVI must equal normalized_difference(nir, red)."""
    red = np.array([[1000, 1500]], dtype="uint16")
    nir = np.array([[3000, 2500]], dtype="uint16")
    assert np.allclose(calculate_ndvi(red, nir), normalized_difference(nir, red))


def test_windowed_matches_whole_file(tmp_path):
    """Windowed processing must give exactly the same result, including at uneven edges."""
    rng = np.random.default_rng(42)
    data = rng.integers(1, 5000, size=(3, 10, 7)).astype("uint16")  # 3 bands, 10 x 7 pixels
    path = tmp_path / "input.tif"
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        width=7,
        height=10,
        count=3,
        dtype="uint16",
        crs="EPSG:32630",
        transform=from_origin(0, 100, 10, 10),
        nodata=0,
    ) as dst:
        dst.write(data)

    bands = {"green": 1, "red": 2, "nir": 3}
    whole = index_from_file(str(path), str(tmp_path / "whole.tif"), "ndvi", bands)
    stats = index_from_file_windowed(
        str(path), str(tmp_path / "win.tif"), "ndvi", bands, block_size=4
    )
    with rasterio.open(tmp_path / "win.tif") as src:
        windowed = src.read(1)

    assert np.allclose(whole, windowed, equal_nan=True)
    assert np.isclose(stats["mean"], np.nanmean(whole))
    assert stats["count"] == np.count_nonzero(~np.isnan(whole))
