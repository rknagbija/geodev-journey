# geodev-journey

![Tests](https://github.com/rknagbija/geodev-journey/actions/workflows/tests.yml/badge.svg)

**geodev** is a Python package for remote sensing analysis: spectral indices (NDVI, NDWI, NDRE), the red-edge position for hyperspectral data, wavelength-based band selection, zonal statistics on grids, and memory-efficient windowed processing of large rasters.

It grew out of my daily learning journey from remote sensing researcher to geospatial software developer (1 hour a day, starting 21 December 2026), and is tested on Sentinel-2 imagery of Nanumba South (Northern Ghana) and DESIS hyperspectral imagery of the Bavarian Forest National Park.

## Features
- **Spectral indices:** NDVI, NDWI and NDRE through one shared `normalized_difference` function, with NoData and negative-reflectance masking
- **Hyperspectral support:** choose bands by wavelength (nm) instead of band number, from a CSV file or the raster metadata
- **Red-edge position (REP):** linear four-point method (Guyot & Baret, 1988), a sensitive indicator of vegetation stress
- **Windowed processing:** handles rasters larger than memory block by block (1,428 MB → 3.5 MB in a test, with identical results)
- **Zonal statistics:** build a grid over a boundary and summarise a raster per cell, with coverage checks
- **Command-line tools:** `geodev-ndvi`, `geodev-index`, `geodev-zonal`, `geodev-rep`
- **Quality:** 20 automated tests, ruff linting and formatting, pre-commit hooks and GitHub Actions CI

## Installation
```bash
git clone https://github.com/rknagbija/geodev-journey.git
cd geodev-journey
conda env create -f environment.yml
conda activate geodev
pip install -e . --no-deps
```

## Usage

### Command line
| Command | What it does |
|---|---|
| `geodev-ndvi` | NDVI from a multiband raster |
| `geodev-index` | NDVI, NDWI or NDRE, with bands chosen by number or by wavelength, processed in blocks |
| `geodev-rep` | Red-edge position from a hyperspectral raster |
| `geodev-zonal` | Grid over a boundary with zonal statistics per cell |

Compute NDVI from any multiband GeoTIFF:
```bash
geodev-ndvi input.tif output.tif --red 3 --nir 7
```

Each command lists all its options with `--help`, for example:
```bash
geodev-index --help
```

### Python
```python
import numpy as np
from geodev import nearest_band, normalized_difference, red_edge_position

# NDVI from two reflectance arrays
red = np.array([[500, 600]])
nir = np.array([[3000, 2500]])
ndvi = normalized_difference(nir, red)

# Choose the band closest to 665 nm from a list of wavelengths
band = nearest_band([492, 560, 665, 704, 740, 783, 833], target_nm=665)  # -> 3

# Red-edge position (nm) from reflectance at 670, 700, 740 and 780 nm
rep = red_edge_position(
    np.array([400]), np.array([1000]), np.array([3400]), np.array([4000])
)  # -> 720.0
```

## Project structure
```
src/geodev/        the package (indices, ndvi, rededge, wavelengths, windowed, zonal)
tests/             pytest tests with small artificial rasters
scripts/           one-off workflows (STAC search, Sentinel-2 composite, DESIS wavelength table)
notebooks/         exploration and time series analysis
config/            wavelength tables for Sentinel-2 and DESIS
```

## Development
```bash
pre-commit install          # run ruff and file checks before every commit
python -m pytest -v         # run the tests
ruff check . && ruff format --check .
```

## License
MIT. See [LICENSE](LICENSE).

## Log
- Day 1 (21 Dec 2026): Installed Git, VS Code and Miniforge; created the geodev environment; made my first commit.
- Day 2 (21 Dec 2026): Learned git status, log, diff and .gitignore.
- Day 3 (21 Dec 2026): Learned branches; wrote my first pyproj script (WGS84 to UTM).
- Day 4 (22 Dec 2026): Opened and merged my first pull request.
- Day 5 (22 Dec 2026): Exported Sentinel-2 for my district from GEE; used gdalinfo, gdallocationinfo and gdalwarp to reproject to UTM 30N and convert Float64 to UInt16 (444 MB → 170 MB).
- Day 6 (22 Dec 2026): Wrote my first rasterio script: NDVI for my home district (mean 0.30, ~1,688 km²).
- Day 7 (22 Dec 2026): Refactored the NDVI script into functions with a command-line interface (argparse); wrote my first pytest tests.
- Day 8 (23 Dec 2026): Set up GitHub Actions CI to run my tests automatically on every push and pull request.
- Day 9 (23 Dec 2026): Used geopandas and rasterstats for zonal statistics: mean NDVI per 5 km grid cell (103 cells). Note: the NDVI raster covers ~94% of the district; 7 eastern cells are flagged for insufficient data.
- Day 10 (23 Dec 2026): Searched Earth Search (STAC) for Sentinel-2 L2A scenes over my district with pystac-client: 66 scenes (<5% cloud, Jan–Mar 2026) across 6 tiles in UTM zones 30 and 31. part 2 of day 1o is loading the pixels from the cloud
- Day 10 (23 Dec 2026): Searched STAC (Earth Search) and built a cloud-free Sentinel-2 composite for the full district with odc-stac and dask, straight from the cloud. Found and fixed three silent bugs (negative reflectance, wrong offset, NoData) by checking results against GEE and the district area. Full-district NDVI: mean 0.311 over 1,793 km²; all 103 grid cells now covered.
- Day 11 (24 Dec 2026): Turned the NDVI code into an installable Python package (`geodev`) with pyproject.toml, an editable install and a `geodev-ndvi` command-line tool.
- Day 12 (25 Dec 2026): Added environment.yml for one-command setup; turned zonal statistics into a general `geodev-zonal` tool (any boundary, raster CRS, pixel size and cell size) with tests on an artificial raster. Package version 0.2.0.
- Day 13 (25 Dec 2026): Explored the full-district NDVI in a Jupyter notebook: statistics, histogram, data-driven colour stretch, area per vegetation class and the zonal grid; interpreted patterns with local knowledge (seasonal farmland, towns along the main road, sacred groves).
- Day 14 (26 Dec 2026): Review quiz (5/6). Added NDWI via a shared `normalized_difference` function (DRY), a general `geodev-index` command, and NDWI tests; `geodev-ndvi` kept for backward compatibility. Package version 0.3.0.
- Day 15 (26 Dec 2026): Added windowed (block-by-block) processing with streaming statistics, so index calculation works on rasters larger than memory; measured peak memory whole-file vs windowed; test proves identical results including uneven edge blocks. `geodev-index` now uses windows by default. Package version 0.4.0.
- - Day 16 (27 Dec 2026): Monthly NDVI time series for 2025 from STAC: dry-season low (Jan–Mar), peak in Sep–Oct, farmland varies most, stream stays green; August removed for cloud cover. Found and fixed two silent bugs (clip zero-fill, wrong per-scene offset) by checking against earlier results.
- Day 17 (28 Dec 2026): Bands can now be selected by wavelength (`--red-nm`, `--nir-nm`, ...) from raster metadata or a CSV, with a safety check that refuses bands more than 20 nm away. Tested on Sentinel-2 (10 bands) and DESIS hyperspectral (235 bands, 402–999.5 nm; NDVI mean 0.86 over 242 km² of forest). Package version 0.5.0.
- Day 18 (29 Dec 2026): Added red-edge indices: NDRE (`geodev-index --index ndre`) and the red-edge position (`geodev-rep`, linear four-point method, extrapolated values set to NaN), with a reusable `apply_windowed` helper and tests on artificial spectra. DESIS (June, Bavarian Forest): NDVI 0.859, NDRE 0.635, REP 722 nm (712–739 nm). Package version 0.6.0.
- Day 19 (29 Dec 2026): Code quality: ruff for linting and formatting (configured in pyproject.toml), type hints on the core functions, an explicit public API (`__all__`), pre-commit hooks (ruff, newline and whitespace fixes, YAML check, large-file guard) and a ruff style check in CI.
- Day 20 (30 Dec 2026): Documentation and first release: README with features, installation, usage and project structure; CHANGELOG; MIT license; tag v0.6.0 and GitHub Release.
- Day 21 (30 Dec 2026): SQL and PostGIS: installed PostgreSQL 17 with PostGIS 3.5 (diagnosed a missing libwinpthread-1.dll with the Dependencies tool), added GDAL's PostgreSQL driver (libgdal-pg), loaded the district boundary and NDVI grid with ogr2ogr, and wrote first spatial queries (area, ranking, distance search with ST_DWithin, reprojection, classes).
- Day 22 (31 Dec 2026): Python and PostGIS: new geodev.db module (SQLAlchemy engine, read_postgis/to_postgis helpers, password kept out of code via pgpass), a demo script moving data between files, geopandas and PostGIS, and a round-trip test that skips when no database is available.
- - Day 23 (31 Dec 2026): Spatial joins: downloaded OpenStreetMap places, roads, water and buildings for Nanumba South with osmnx into PostGIS (simplified query outline to avoid an Overpass 413 error, clipped to the boundary), and joined them with the NDVI grid in SQL. The greenest cell (66) contains the Mo River. Only 1,862 buildings are mapped in the district, 30% of them around Lungni: OSM coverage is uneven, a lesson in mapping bias.
- Day 25 (1 Jan 2027): First API: portfolio plan written down (planting advisory map, maize first), and a FastAPI web API (geodev.api) serving NDVI per grid cell from PostGIS, with input validation, SQL parameters against injection, automatic docs at /docs, and tests that swap PostGIS for an in-memory SQLite database.
