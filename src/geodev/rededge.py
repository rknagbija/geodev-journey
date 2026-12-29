"""Red-edge vegetation indices: NDRE and the red-edge position (REP).

Usage:
    geodev-rep INPUT OUTPUT --wavelengths config/desis_wavelengths.csv
"""

import argparse

import numpy as np

from geodev.indices import normalized_difference
from geodev.wavelengths import nearest_band, read_wavelengths
from geodev.windowed import apply_windowed

REP_TARGETS_NM = (670, 700, 740, 780)


def calculate_ndre(rededge, nir, nodata=None):
    """NDRE = (NIR - RedEdge) / (NIR + RedEdge). Less saturated than NDVI in dense canopies."""
    return normalized_difference(nir, rededge, nodata)


def red_edge_position(r670, r700, r740, r780, w700=700.0, w740=740.0):
    """Red-edge position (nm) by the linear four-point method (Guyot & Baret, 1988).

    w700 and w740 are the actual centre wavelengths of the bands used for 700 and 740 nm.
    Pixels with non-positive reflectance, where R740 <= R700, or where the result falls
    outside [w700, w740] (extrapolation, not a valid red edge) are set to NaN.
    """
    r670, r700, r740, r780 = (np.asarray(b, dtype="float32") for b in (r670, r700, r740, r780))

    valid = (r670 > 0) & (r700 > 0) & (r740 > 0) & (r780 > 0) & (r740 > r700)

    result = np.full(r670.shape, np.nan, dtype="float32")
    r_rededge = (r670[valid] + r780[valid]) / 2
    result[valid] = w700 + (w740 - w700) * (r_rededge - r700[valid]) / (r740[valid] - r700[valid])

    result[(result < w700) | (result > w740)] = np.nan
    return result


def main():
    parser = argparse.ArgumentParser(description="Compute the red-edge position (REP) in nm.")
    parser.add_argument("input", help="Path to the input multiband raster")
    parser.add_argument("output", help="Path for the output REP GeoTIFF")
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
        wavelengths = read_wavelengths(args.input, args.wavelengths)
        bands = [nearest_band(wavelengths, target, args.max_diff_nm) for target in REP_TARGETS_NM]
    except ValueError as error:
        raise SystemExit(f"Error: {error}") from None

    for target, band in zip(REP_TARGETS_NM, bands, strict=True):
        print(f"{target} nm -> band {band} ({wavelengths[band - 1]:.1f} nm)")

    w700 = wavelengths[bands[1] - 1]
    w740 = wavelengths[bands[2] - 1]

    def rep(r670, r700, r740, r780):
        return red_edge_position(r670, r700, r740, r780, w700, w740)

    stats = apply_windowed(args.input, args.output, bands, rep, "REP (nm)", args.block_size)

    print(f"Valid pixels: {stats['count']:,}")
    print(f"REP min:      {stats['min']:.1f} nm")
    print(f"REP max:      {stats['max']:.1f} nm")
    print(f"REP mean:     {stats['mean']:.1f} nm")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
