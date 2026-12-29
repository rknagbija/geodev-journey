"""geodev: geospatial tools from my geodev-journey."""

from geodev.indices import (
    calculate_ndvi,
    calculate_ndwi,
    index_from_file_windowed,
    normalized_difference,
)
from geodev.ndvi import ndvi_from_file
from geodev.rededge import calculate_ndre, red_edge_position
from geodev.wavelengths import nearest_band, read_wavelengths
from geodev.windowed import apply_windowed
from geodev.zonal import make_grid, zonal_summary

__all__ = [
    "apply_windowed",
    "calculate_ndre",
    "calculate_ndvi",
    "calculate_ndwi",
    "index_from_file_windowed",
    "make_grid",
    "ndvi_from_file",
    "nearest_band",
    "normalized_difference",
    "read_wavelengths",
    "red_edge_position",
    "zonal_summary",
]

__version__ = "0.6.0"
