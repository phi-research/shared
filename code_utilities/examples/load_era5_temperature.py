"""Download daily ERA5-Land 2 m temperature for the points in
`locations_sample.csv` and write the results to `era5_temperature.csv`.

Run from the `shared/` folder:

    python examples/load_era5_temperature.py
"""

from pathlib import Path

import pandas as pd

from phi_shared.data_loaders import download_era5_temperature

HERE = Path(__file__).resolve().parent

# 1. Read the lat/lon CSV. Columns required: lat, lon. Optional: id.
locations = pd.read_csv(HERE / "locations_sample.csv")

# 2. Pick a date range. Pass YYYY-MM-DD strings; end_date is exclusive.
start_date = "2024-06-01"
end_date = "2024-06-08"

# 3. Fetch. Pass project="ee-your-project" if you are on a new GEE account.
df = download_era5_temperature(
    locations,
    start_date=start_date,
    end_date=end_date,
    band="temperature_2m",
    convert_to_celsius=True,
    output_csv=str(HERE / "era5_temperature.csv"),
    # project="ee-your-project-id",
)

print(df.head())
print(f"\nWrote {len(df)} rows to {HERE / 'era5_temperature.csv'}")
