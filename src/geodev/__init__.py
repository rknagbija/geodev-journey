"""geodev: geospatial tools from my geodev-journey."""

from geodev.indices import (
    calculate_ndvi,
    calculate_ndwi,
    index_from_file_windowed,
    normalized_difference,
)
from geodev.ndvi import ndvi_from_file
from geodev.wavelengths import nearest_band, read_wavelengths
from geodev.zonal import make_grid, zonal_summary

__version__ = "0.5.0"
