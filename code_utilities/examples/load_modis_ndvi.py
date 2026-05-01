"""Download MODIS NDVI for the points in `locations_sample.csv` and write
the results to `modis_ndvi.csv`.

Run from the `shared/` folder:

    python examples/load_modis_ndvi.py
"""

from pathlib import Path

import pandas as pd

from phi_shared.data_loaders import download_modis_ndvi

HERE = Path(__file__).resolve().parent

# 1. Read the lat/lon CSV. Columns required: lat, lon. Optional: id.
locations = pd.read_csv(HERE / "locations_sample.csv")

# 2. Pick a date range. Pass YYYY-MM-DD strings; end_date is exclusive.
start_date = "2024-01-01"
end_date = "2025-01-01"

# 3. Fetch. Pass project="ee-your-project" if you are on a new GEE account.
#    aggregation="composite" -> one row per (point, 16-day composite)
#    aggregation="monthly"   -> mean NDVI per (point, month)
#    aggregation="annual"    -> mean NDVI per (point, year)
#    aggregation="mean"      -> single per-point mean over the window
df = download_modis_ndvi(
    locations,
    start_date=start_date,
    end_date=end_date,
    aggregation="composite",
    output_csv=str(HERE / "modis_ndvi.csv"),
    # project="ee-your-project-id",
)

print(df.head())
print(f"\nWrote {len(df)} rows to {HERE / 'modis_ndvi.csv'}")
