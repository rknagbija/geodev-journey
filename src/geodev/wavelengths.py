"""Select raster bands by wavelength instead of by band number."""

import numpy as np
import pandas as pd
import rasterio


def read_wavelengths(raster_path, csv_path=None):
    """Return the centre wavelength (nm) of every band of a raster.

    Uses a CSV (columns: band, wavelength_nm) if given, otherwise the
    per-band 'wavelength' metadata stored in the raster itself.
    """
    with rasterio.open(raster_path) as src:
        band_count = src.count
        tag_values = [src.tags(i).get("wavelength") for i in range(1, band_count + 1)]

    if csv_path is not None:
        table = pd.read_csv(csv_path).sort_values("band")
        wavelengths = table["wavelength_nm"].to_numpy(dtype=float)
        if len(wavelengths) != band_count:
            raise ValueError(
                f"The CSV lists {len(wavelengths)} bands, but the raster has {band_count}."
            )
    elif all(value is not None for value in tag_values):
        wavelengths = np.array(tag_values, dtype=float)
    else:
        raise ValueError(
            "No wavelengths found in the raster metadata. "
            "Provide a CSV with --wavelengths (columns: band, wavelength_nm)."
        )

    if wavelengths.max() < 10:       # values given in micrometres, convert to nm
        wavelengths = wavelengths * 1000
    return wavelengths


def nearest_band(wavelengths, target_nm, max_diff_nm=20):
    """Return the 1-based number of the band closest to target_nm.

    Raises ValueError if no band lies within max_diff_nm of the target.
    """
    wavelengths = np.asarray(wavelengths, dtype=float)
    index = int(np.argmin(np.abs(wavelengths - target_nm)))
    difference = abs(wavelengths[index] - target_nm)
    if difference > max_diff_nm:
        raise ValueError(
            f"No band within {max_diff_nm} nm of {target_nm} nm "
            f"(closest is {wavelengths[index]:.1f} nm)."
        )
    return index + 1