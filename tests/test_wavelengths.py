"""Tests for selecting bands by wavelength."""

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

from geodev.wavelengths import nearest_band, read_wavelengths

SENTINEL2 = [492, 560, 665, 704, 740, 783, 833, 865, 1614, 2202]


def test_nearest_band_picks_red_and_nir():
    """665 nm is band 3; 842 nm is closest to band 7 (833 nm)."""
    assert nearest_band(SENTINEL2, 665) == 3
    assert nearest_band(SENTINEL2, 842) == 7


def test_nearest_band_refuses_when_too_far():
    """A VNIR-only sensor has no band near 1610 nm: this must raise, not guess."""
    vnir_only = [450, 550, 665, 800, 950]
    with pytest.raises(ValueError):
        nearest_band(vnir_only, 1610)


def test_read_wavelengths_from_csv(tmp_path):
    """Wavelengths are read from a CSV and must match the raster's band count."""
    raster = tmp_path / "image.tif"
    with rasterio.open(
        raster,
        "w",
        driver="GTiff",
        width=2,
        height=2,
        count=3,
        dtype="uint16",
        crs="EPSG:32630",
        transform=from_origin(0, 20, 10, 10),
    ) as dst:
        dst.write(np.ones((3, 2, 2), dtype="uint16"))

    csv = tmp_path / "wavelengths.csv"
    csv.write_text("band,wavelength_nm\n1,560\n2,665\n3,842\n")
    assert np.allclose(read_wavelengths(raster, csv), [560, 665, 842])


def test_read_wavelengths_from_metadata_in_micrometres(tmp_path):
    """Wavelengths stored in the raster metadata in µm are converted to nm."""
    raster = tmp_path / "image.tif"
    with rasterio.open(
        raster,
        "w",
        driver="GTiff",
        width=2,
        height=2,
        count=2,
        dtype="uint16",
        crs="EPSG:32630",
        transform=from_origin(0, 20, 10, 10),
    ) as dst:
        dst.write(np.ones((2, 2, 2), dtype="uint16"))
        dst.update_tags(1, wavelength="0.665")
        dst.update_tags(2, wavelength="0.842")

    assert np.allclose(read_wavelengths(raster), [665, 842])
