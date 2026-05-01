"""Download VIIRS monthly nightlights for the points in `locations_sample.csv`
and write the results to `viirs_nightlights.csv`.

Run from the `shared/` folder:

    python examples/load_viirs_nightlights.py
"""

from pathlib import Path

import pandas as pd

from phi_shared.data_loaders import download_viirs_nightlights

HERE = Path(__file__).resolve().parent

# 1. Read the lat/lon CSV. Columns required: lat, lon. Optional: id.
locations = pd.read_csv(HERE / "locations_sample.csv")

# 2. Pick a date range (>= 2014-01-01). end_date is exclusive.
start_date = "2023-01-01"
end_date = "2024-01-01"

# 3. Fetch. Pass project="ee-your-project" if you are on a new GEE account.
#    aggregation="monthly" -> one row per (point, month) with avg_rad
#    aggregation="annual"  -> mean radiance per (point, year)
#    aggregation="mean"    -> single per-point mean over the window
df = download_viirs_nightlights(
    locations,
    start_date=start_date,
    end_date=end_date,
    aggregation="monthly",
    output_csv=str(HERE / "viirs_nightlights.csv"),
    # project="ee-your-project-id",
)

print(df.head())
print(f"\nWrote {len(df)} rows to {HERE / 'viirs_nightlights.csv'}")
