# Code Utilities — `phi_shared`

Reusable Python utilities used across the lab's [papers](https://github.com/phi-research/papers) and [dashboards](https://github.com/phi-research/dashboards). Currently focused on **Earth-Engine-backed data loaders** that fetch climate, Earth-observation, and satellite-embedding data at lat/lon points.

---

## Layout

```
code_utilities/
├── phi_shared/
│   ├── __init__.py
│   └── data_loaders/
│       ├── _gee.py                # GEE auth helper (internal)
│       ├── era5.py                # download_era5_temperature
│       ├── chirps.py              # download_chirps_rainfall
│       ├── modis_ndvi.py          # download_modis_ndvi
│       ├── viirs_nightlights.py   # download_viirs_nightlights
│       └── alphaearth.py          # download_alphaearth_embeddings
├── examples/
│   ├── locations_sample.csv               # 6 lat/lon points (Oxford, Karachi, …)
│   ├── load_era5_temperature.py
│   ├── load_chirps_rainfall.py
│   ├── load_modis_ndvi.py
│   ├── load_viirs_nightlights.py
│   └── load_alphaearth_embeddings.py
├── pyproject.toml
└── requirements.txt
```

---

## Install

```bash
# Editable install for development
git clone https://github.com/phi-research/shared.git
cd shared/code_utilities
pip install -e .
```

Or directly from GitHub (no clone):

```bash
pip install "git+https://github.com/phi-research/shared.git#subdirectory=code_utilities"
```

Requires Python ≥ 3.10.

### First-time Earth Engine setup

Both loaders use Google Earth Engine. Authenticate once per machine:

```bash
earthengine authenticate
```

If you signed up for GEE recently you also need a Cloud project. Create one at <https://code.earthengine.google.com/> and pass its ID via the `project=` argument on every call.

---

## Available loaders

| Function | Source dataset | Returns |
|----------|----------------|---------|
| `download_era5_temperature(locations, start_date, end_date, …)` | [ECMWF/ERA5_LAND/DAILY_AGGR](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR) | Long-format DataFrame: `id, lat, lon, date, temperature_2m` (Celsius by default; pass `convert_to_celsius=False` for Kelvin) |
| `download_chirps_rainfall(locations, start_date, end_date, aggregation="daily", …)` | [UCSB-CHG/CHIRPS/DAILY](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY) | Long-format DataFrame: `id, lat, lon, date, precipitation_mm`. Switch to `aggregation="monthly"` / `"total"` for per-(point, month) sums or per-point totals. |
| `download_modis_ndvi(locations, start_date, end_date, aggregation="composite", …)` | [MODIS/061/MOD13Q1](https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1) | Long-format DataFrame: `id, lat, lon, date, ndvi` (rescaled to [-1, 1]). Aggregations: `"composite"` (16-day, default) / `"monthly"` / `"annual"` / `"mean"`. |
| `download_viirs_nightlights(locations, start_date, end_date, aggregation="monthly", …)` | [NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG](https://developers.google.com/earth-engine/datasets/catalog/NOAA_VIIRS_DNB_MONTHLY_V1_VCMSLCFG) | Long-format DataFrame: `id, lat, lon, month, avg_rad` (nW/cm²/sr). Aggregations: `"monthly"` (default) / `"annual"` / `"mean"`. |
| `download_alphaearth_embeddings(locations, year, …)` | [GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL) | Wide DataFrame: `id, lat, lon, A00..A63` (64-D embedding per point) |

All loaders accept any DataFrame with `lat`/`lon` columns (auto-generates `id` if missing), chunk requests at `chunk_size=500` points to avoid GEE timeouts, and can write directly to a CSV via `output_csv=...`.

---

## Quick example

```python
import pandas as pd
from phi_shared.data_loaders import (
    download_era5_temperature,
    download_chirps_rainfall,
    download_modis_ndvi,
    download_viirs_nightlights,
    download_alphaearth_embeddings,
)

pts = pd.read_csv("examples/locations_sample.csv")  # id,lat,lon
PROJECT = "ee-your-project-id"  # required for new GEE accounts

temps = download_era5_temperature(pts, "2024-06-01", "2024-06-08", project=PROJECT)
rain  = download_chirps_rainfall(pts, "2024-06-01", "2024-07-01", aggregation="daily", project=PROJECT)
ndvi  = download_modis_ndvi(pts, "2024-01-01", "2025-01-01", aggregation="monthly", project=PROJECT)
ntl   = download_viirs_nightlights(pts, "2023-01-01", "2024-01-01", aggregation="annual", project=PROJECT)
emb   = download_alphaearth_embeddings(pts, year=2023, project=PROJECT)
```

The four time-series loaders together cover the M-LSTM input feature stack
(temperature, rainfall, NDVI, nightlights) on a consistent API. AlphaEarth
gives you a learned 64-D representation when you'd rather not engineer
features by hand.

---

## Adding a new loader

The data-loader files all follow the same shape — `_sample_*` helper does the GEE work, the public `download_*` function handles aggregation and CSV output. Mirror an existing file (e.g. `chirps.py`) and add the function to the public re-exports in `phi_shared/data_loaders/__init__.py`.

---

## Run the examples end-to-end

```bash
cd shared/code_utilities
pip install -e .
earthengine authenticate                     # one-off
python examples/load_era5_temperature.py     # writes era5_temperature.csv
python examples/load_chirps_rainfall.py
python examples/load_modis_ndvi.py
python examples/load_viirs_nightlights.py
python examples/load_alphaearth_embeddings.py
```
