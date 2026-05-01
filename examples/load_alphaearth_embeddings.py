"""Download AlphaEarth annual satellite embeddings for the points in
`locations_sample.csv` and write the results to `alphaearth_embeddings.csv`.

Run from the `shared/` folder:

    python examples/load_alphaearth_embeddings.py
"""

from pathlib import Path

import pandas as pd

from phi_shared.data_loaders import download_alphaearth_embeddings

HERE = Path(__file__).resolve().parent

# 1. Read the lat/lon CSV. Columns required: lat, lon. Optional: id.
locations = pd.read_csv(HERE / "locations_sample.csv")

# 2. Pick a year (AlphaEarth annual coverage starts in 2017).
year = 2023

# 3. Fetch. Pass project="ee-your-project" if you are on a new GEE account.
df = download_alphaearth_embeddings(
    locations,
    year=year,
    output_csv=str(HERE / "alphaearth_embeddings.csv"),
    # project="ee-your-project-id",
)

print(df.head())
print(f"\nWrote {len(df)} rows × {df.shape[1]} cols to "
      f"{HERE / 'alphaearth_embeddings.csv'}")
