# Shared — Oxford Planetary Health Informatics Lab

The lab's **shared resources** repository — a single home for things used by more than one project, plus lab-wide operational documents.

It serves two purposes:

1. **Code utilities** — reusable modules (data loaders, geospatial helpers, statistics, plotting) imported by our [papers](https://github.com/phi-research/papers) and [dashboards](https://github.com/phi-research/dashboards) so we don't copy-paste the same code into every project.
2. **Lab resources** — living documents the whole lab uses, e.g. conference deadline trackers, shared templates, and onboarding notes.

---

## About the Lab

The [Planetary Health Informatics Lab](https://www.ndorms.ox.ac.uk/research/research-groups/planetary-health-informatics-1), based in the Nuffield Department of Orthopaedics, Rheumatology and Musculoskeletal Sciences (NDORMS) at the University of Oxford, is led by [Dr Sara Khalid](https://www.ndorms.ox.ac.uk/team/sara-khalid). It is part of our flagship platform [TerraHealth](https://www.terrahealth.net/) ([repo](https://github.com/phi-research/terrahealth)).

---

## Contents

### 📅 Lab resources

| File | Purpose |
|------|---------|
| [`PHI Conference Tracker.xlsx`](PHI%20Conference%20Tracker.xlsx) | Living spreadsheet tracking conference deadlines (CFPs, abstract / paper deadlines, notification dates, venues) relevant to the lab. **Update in place** as new conferences come in or deadlines change. |

> When you add a new lab-wide document, list it here so it's discoverable.

### 🧰 Code utilities

The `phi_shared` Python package ships reusable helpers used across the lab's papers and dashboards. Currently focused on Earth-Engine-backed data loaders.

```
shared/
├── phi_shared/
│   └── data_loaders/
│       ├── era5.py          # download_era5_temperature
│       ├── alphaearth.py    # download_alphaearth_embeddings
│       └── chirps.py        # download_chirps_rainfall
├── examples/
│   ├── locations_sample.csv          # 6 lat/lon points
│   ├── load_era5_temperature.py      # runnable end-to-end example
│   ├── load_alphaearth_embeddings.py # runnable end-to-end example
│   └── load_chirps_rainfall.py       # runnable end-to-end example
├── pyproject.toml
└── requirements.txt
```

The rule of thumb for promoting code into `shared/`: if you'd write the same function twice in two different repos, lift it here and import it.

#### Available loaders

| Function | Source dataset | Returns |
|----------|----------------|---------|
| `download_era5_temperature(locations, start_date, end_date, …)` | [ECMWF/ERA5_LAND/DAILY_AGGR](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR) on GEE | Long-format DataFrame: `id, lat, lon, date, temperature_2m` (Celsius by default; pass `convert_to_celsius=False` for Kelvin) |
| `download_alphaearth_embeddings(locations, year, …)` | [GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL) on GEE | Wide DataFrame: `id, lat, lon, A00..A63` (64-D embedding per point) |
| `download_chirps_rainfall(locations, start_date, end_date, aggregation="daily", …)` | [UCSB-CHG/CHIRPS/DAILY](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY) on GEE | Long-format DataFrame: `id, lat, lon, date, precipitation_mm` (or per-month / per-point totals when `aggregation="monthly"` / `"total"`) |

Both accept any DataFrame with `lat` and `lon` columns (optional `id` column), chunk requests automatically (default `chunk_size=500`), and can write directly to a CSV via `output_csv=...`.

#### Quick example

```python
import pandas as pd
from phi_shared.data_loaders import (
    download_era5_temperature,
    download_alphaearth_embeddings,
    download_chirps_rainfall,
)

pts = pd.read_csv("examples/locations_sample.csv")  # id,lat,lon

temps = download_era5_temperature(
    pts,
    start_date="2024-06-01",
    end_date="2024-06-08",
    project="ee-your-project-id",  # required for new GEE accounts
)

emb = download_alphaearth_embeddings(
    pts,
    year=2023,
    project="ee-your-project-id",
)

rain = download_chirps_rainfall(
    pts,
    start_date="2024-06-01",
    end_date="2024-07-01",
    aggregation="daily",  # or "monthly" / "total"
    project="ee-your-project-id",
)
```

#### First-time GEE setup

Both loaders use Google Earth Engine and require a one-off authentication on each machine:

```bash
pip install earthengine-api
earthengine authenticate
```

If you signed up for GEE recently, you also need a Cloud project. Create one at https://code.earthengine.google.com/ and pass its ID via the `project=` argument.

---

## Working with this Repo

### Pull the latest before editing the conference tracker

```bash
git clone https://github.com/phi-research/shared.git   # first time
git pull                                                # every time after
```

### Update the conference tracker

1. Open `PHI Conference Tracker.xlsx` in Excel / Google Sheets / LibreOffice.
2. Make your changes.
3. Save, then commit and push:

```bash
git add "PHI Conference Tracker.xlsx"
git commit -m "Update conference tracker: <what changed>"
git push
```

> ⚠️ Excel files are binary, so git can't merge concurrent edits cleanly. **Coordinate before making big changes** (e.g. ping the lab Slack / chat) and pull immediately before editing to minimise conflicts. For frequent edits, consider mirroring this in a Google Sheet and treating the xlsx as a periodic snapshot.

### Install the code utilities

```bash
# Editable install for development:
git clone https://github.com/phi-research/shared.git
cd shared
pip install -e .

# Or directly from GitHub:
pip install git+https://github.com/phi-research/shared.git
```

```python
from phi_shared.data_loaders import (
    download_era5_temperature,
    download_alphaearth_embeddings,
    download_chirps_rainfall,
)
```

Requires Python ≥ 3.10. Authenticate Earth Engine once with `earthengine authenticate` before first use.

---

## Contributing

- **Code:** open an issue first for substantial changes; PRs welcome.
- **Lab documents:** push directly to `main` — these are living docs, not code, and no review gate is needed.

---

## Contact

- **Lab:** [Planetary Health Informatics Lab](https://www.ndorms.ox.ac.uk/research/research-groups/planetary-health-informatics-1), NDORMS, University of Oxford
- **Head of Lab:** [Dr Sara Khalid](https://www.ndorms.ox.ac.uk/team/sara-khalid)
- **GitHub:** [@phi-research](https://github.com/phi-research)
- **Email:** orms1036@ox.ac.uk

---

## License

Code in this repository is released under the **MIT License** (see `LICENSE`). Lab resources (e.g. the conference tracker) are internal lab documents — please don't redistribute outside the lab without checking with the team.

---

_Open science for a healthier planet._
