"""Download CHIRPS daily rainfall for the points in `locations_sample.csv`
and write the results to `chirps_rainfall.csv`.

Run from the `shared/` folder:

    python examples/load_chirps_rainfall.py
"""

from pathlib import Path

import pandas as pd

from phi_shared.data_loaders import download_chirps_rainfall

HERE = Path(__file__).resolve().parent

# 1. Read the lat/lon CSV. Columns required: lat, lon. Optional: id.
locations = pd.read_csv(HERE / "locations_sample.csv")

# 2. Pick a date range. Pass YYYY-MM-DD strings; end_date is exclusive.
start_date = "2024-06-01"
end_date = "2024-07-01"

# 3. Fetch. Pass project="ee-your-project" if you are on a new GEE account.
#    aggregation="daily"   -> one row per (point, day)
#    aggregation="monthly" -> one row per (point, month) with summed rainfall
#    aggregation="total"   -> one row per point with summed rainfall over window
df = download_chirps_rainfall(
    locations,
    start_date=start_date,
    end_date=end_date,
    aggregation="daily",
    output_csv=str(HERE / "chirps_rainfall.csv"),
    # project="ee-your-project-id",
)

print(df.head())
print(f"\nWrote {len(df)} rows to {HERE / 'chirps_rainfall.csv'}")
