"""Apply any per-pixel calculation to a raster block by block."""

import numpy as np
import rasterio
from rasterio.windows import Window


def apply_windowed(input_path, output_path, band_numbers, func, description, block_size=1024):
    """Read the given bands block by block, apply func(*bands) and write one float32 band.

    Returns streaming statistics: count, min, max and mean of the valid (non-NaN) results.
    """
    count = 0
    total = 0.0
    minimum = np.inf
    maximum = -np.inf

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

                    arrays = [src.read(band, window=window) for band in band_numbers]
                    result = func(*arrays).astype("float32")
                    dst.write(result, 1, window=window)

                    values = result[~np.isnan(result)]
                    if values.size:
                        count += values.size
                        total += values.sum(dtype="float64")
                        minimum = min(minimum, values.min())
                        maximum = max(maximum, values.max())

            dst.set_band_description(1, description)

    return {
        "count": count,
        "min": float(minimum),
        "max": float(maximum),
        "mean": total / count if count else float("nan"),
    }
