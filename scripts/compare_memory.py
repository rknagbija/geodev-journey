"""Compare peak memory and time: whole-file versus windowed index calculation."""

import time
import tracemalloc

import numpy as np
import rasterio

from geodev.indices import index_from_file, index_from_file_windowed

INPUT = "data/nanumba_s2_janfeb2026.tif"  # the original 444 MB Float64 GEE export
BANDS = {"green": 2, "red": 3, "nir": 7}


def measure(func, *args, **kwargs):
    """Run a function and return (peak memory in MB, time in seconds)."""
    tracemalloc.start()
    start = time.perf_counter()
    func(*args, **kwargs)
    seconds = time.perf_counter() - start
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1_000_000, seconds


whole_mb, whole_s = measure(index_from_file, INPUT, "data/ndvi_whole.tif", "ndvi", BANDS)
print(f"Whole file: peak memory {whole_mb:8.1f} MB, time {whole_s:5.1f} s")

for block in (2048, 512, 256):
    win_mb, win_s = measure(
        index_from_file_windowed,
        INPUT,
        f"data/ndvi_win_{block}.tif",
        "ndvi",
        BANDS,
        block_size=block,
    )
    print(f"Windowed {block:>4}: peak memory {win_mb:8.1f} MB, time {win_s:5.1f} s")

# Do both methods give the same result?
with rasterio.open("data/ndvi_whole.tif") as a, rasterio.open("data/ndvi_win_512.tif") as b:
    same = np.allclose(a.read(1), b.read(1), equal_nan=True)
print(f"Identical results: {same}")
