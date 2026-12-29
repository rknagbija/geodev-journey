"""Normalized difference spectral indices (NDVI, NDWI) for multiband rasters.

Usage:
    geodev-index INPUT OUTPUT --index ndvi --red 3 --nir 7
    geodev-index INPUT OUTPUT --index ndwi --green 2 --nir 7
"""

import argparse

import numpy as np
import rasterio
from rasterio.windows import Window

from geodev.wavelengths import nearest_band, read_wavelengths


def normalized_difference(a: np.ndarray, b: np.ndarray, nodata: float | None = None) -> np.ndarray:
    """Return (a - b) / (a + b) as a float32 array.

    Pixels that are NoData, or where a or b is not positive, are set to NaN.
    """
    a = a.astype("float32")
    b = b.astype("float32")

    valid = (a > 0) & (b > 0)
    if nodata is not None:
        valid &= (a != nodata) & (b != nodata)

    result = np.full(a.shape, np.nan, dtype="float32")
    result[valid] = (a[valid] - b[valid]) / (a[valid] + b[valid])
    return result


def calculate_ndvi(red: np.ndarray, nir: np.ndarray, nodata: float | None = None) -> np.ndarray:
    """NDVI = (NIR - Red) / (NIR + Red). High for green vegetation."""
    return normalized_difference(nir, red, nodata)


def calculate_ndwi(green: np.ndarray, nir: np.ndarray, nodata: float | None = None) -> np.ndarray:
    """NDWI = (Green - NIR) / (Green + NIR). Positive for open water."""
    return normalized_difference(green, nir, nodata)


# Which bands each index needs, in the order (a, b) of the formula
INDICES = {
    "ndvi": ("nir", "red"),
    "ndwi": ("green", "nir"),
    "ndre": ("nir", "rededge"),
}


def index_from_file(input_path, output_path, index, bands):
    """Read the bands an index needs, compute it and save it as a GeoTIFF.

    `bands` maps band roles to band numbers, e.g. {"green": 2, "red": 3, "nir": 7}.
    """
    role_a, role_b = INDICES[index]
    with rasterio.open(input_path) as src:
        a = src.read(bands[role_a])
        b = src.read(bands[role_b])
        profile = src.profile
        nodata = src.nodata

    result = normalized_difference(a, b, nodata)

    profile.update(count=1, dtype="float32", nodata=np.nan, compress="deflate", predictor=3)
    with rasterio.open(output_path, "w", **profile) as dst:
        dst.write(result, 1)
        dst.set_band_description(1, index.upper())

    return result


def index_from_file_windowed(input_path, output_path, index, bands, block_size=1024):
    """Compute an index block by block, so memory use stays small for any file size.

    Returns streaming statistics: count, min, max, mean and positive_share.
    """
    role_a, role_b = INDICES[index]

    count = 0
    total = 0.0
    minimum = np.inf
    maximum = -np.inf
    positive = 0

    with rasterio.open(input_path) as src:
        profile = src.profile
        profile.update(count=1, dtype="float32", nodata=np.nan, compress="deflate", predictor=3)

        with rasterio.open(output_path, "w", **profile) as dst:
            for row in range(0, src.height, block_size):
                for col in range(0, src.width, block_size):
                    window = Window(
                        col,
                        row,
                        min(block_size, src.width - col),
                        min(block_size, src.height - row),
                    )

                    a = src.read(bands[role_a], window=window)
                    b = src.read(bands[role_b], window=window)
                    result = normalized_difference(a, b, src.nodata)
                    dst.write(result, 1, window=window)

                    values = result[~np.isnan(result)]
                    if values.size:
                        count += values.size
                        total += values.sum(dtype="float64")
                        minimum = min(minimum, values.min())
                        maximum = max(maximum, values.max())
                        positive += (values > 0).sum()

            dst.set_band_description(1, index.upper())

    return {
        "count": count,
        "min": float(minimum),
        "max": float(maximum),
        "mean": total / count if count else float("nan"),
        "positive_share": positive / count if count else float("nan"),
    }


def resolve_bands(args):
    """Return band numbers, looked up by wavelength where --*-nm options are given."""
    bands = {"green": args.green, "red": args.red, "nir": args.nir, "rededge": args.rededge}
    targets = {
        "green": args.green_nm,
        "red": args.red_nm,
        "nir": args.nir_nm,
        "rededge": args.rededge_nm,
    }

    if any(target is not None for target in targets.values()):
        wavelengths = read_wavelengths(args.input, args.wavelengths)
        for role, target in targets.items():
            if target is not None:
                bands[role] = nearest_band(wavelengths, target, args.max_diff_nm)
                chosen = wavelengths[bands[role] - 1]
                print(f"{role:>5}: band {bands[role]} ({chosen:.1f} nm, asked for {target:.0f} nm)")
    return bands


def main():
    parser = argparse.ArgumentParser(description="Compute a normalized difference index.")
    parser.add_argument("input", help="Path to the input multiband GeoTIFF")
    parser.add_argument("output", help="Path for the output index GeoTIFF")
    parser.add_argument(
        "--index", choices=sorted(INDICES), required=True, help="Which index to compute"
    )
    parser.add_argument("--green", type=int, default=2, help="Green band number (default: 2)")
    parser.add_argument("--red", type=int, default=3, help="Red band number (default: 3)")
    parser.add_argument("--nir", type=int, default=7, help="NIR band number (default: 7)")
    parser.add_argument("--rededge", type=int, default=4, help="Red-edge band number (default: 4)")
    parser.add_argument("--green-nm", type=float, help="Choose the green band by wavelength (nm)")
    parser.add_argument("--red-nm", type=float, help="Choose the red band by wavelength (nm)")
    parser.add_argument("--nir-nm", type=float, help="Choose the NIR band by wavelength (nm)")
    parser.add_argument(
        "--rededge-nm", type=float, help="Choose the red-edge band by wavelength (nm)"
    )
    parser.add_argument(
        "--wavelengths", help="CSV with columns band, wavelength_nm (if not in the raster metadata)"
    )
    parser.add_argument(
        "--max-diff-nm",
        type=float,
        default=20,
        help="Maximum allowed distance to the nearest band in nm (default: 20)",
    )
    parser.add_argument(
        "--block-size",
        type=int,
        default=1024,
        help="Process the raster in blocks of this many pixels (default: 1024)",
    )
    args = parser.parse_args()

    try:
        bands = resolve_bands(args)
    except ValueError as error:
        raise SystemExit(f"Error: {error}") from None

    stats = index_from_file_windowed(args.input, args.output, args.index, bands, args.block_size)

    name = args.index.upper()
    print(f"Valid pixels:  {stats['count']:,}")
    print(f"{name} min:    {stats['min']:.3f}")
    print(f"{name} max:    {stats['max']:.3f}")
    print(f"{name} mean:   {stats['mean']:.3f}")
    print(f"Pixels > 0:    {stats['positive_share'] * 100:.1f}%")
    print(f"Saved: {args.output}")
