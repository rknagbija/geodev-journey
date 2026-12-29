"""Convert the DESIS band list (Excel) into config/desis_wavelengths.csv."""

import pandas as pd

EXCEL = "data/DESIS/WaveBands_Desis.xlsx"
CSV = "config/desis_wavelengths.csv"
EXPECTED_BANDS = 235

table = pd.read_excel(EXCEL)

csv_table = pd.DataFrame(
    {
        "band": table["Band No"].str.extract(r"(\d+)")[0].astype(int),
        "wavelength_nm": table["Central Wavelength"].astype(float),
    }
).sort_values("band")

if len(csv_table) != EXPECTED_BANDS:
    raise SystemExit(f"Expected {EXPECTED_BANDS} bands, found {len(csv_table)}.")

csv_table.to_csv(CSV, index=False)
print(f"Saved {len(csv_table)} bands to {CSV}")
print(f"Range: {csv_table['wavelength_nm'].min():.1f} – {csv_table['wavelength_nm'].max():.1f} nm")
