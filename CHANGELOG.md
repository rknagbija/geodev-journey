# Changelog

All notable changes to this project are listed here, newest first.
Versions follow [semantic versioning](https://semver.org/).

## [0.6.0] - 2026-12-30

First public release.

### Added
- Spectral indices NDVI, NDWI and NDRE through a shared `normalized_difference` function
- Masking of NoData and negative reflectance
- Band selection by wavelength (`read_wavelengths`, `nearest_band`), with wavelength tables for Sentinel-2 and DESIS
- Red-edge position with the linear four-point method, with values outside 700–740 nm masked
- Windowed processing (`apply_windowed`, `index_from_file_windowed`) for rasters larger than memory
- Grid creation and zonal statistics with coverage checks (`make_grid`, `zonal_summary`)
- Command-line tools `geodev-ndvi`, `geodev-index`, `geodev-zonal` and `geodev-rep`
- 20 pytest tests, GitHub Actions CI, ruff and pre-commit hooks
