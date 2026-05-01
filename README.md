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

### 🧰 Code utilities *(empty for now — will populate as we extract reusable code)*

```
shared/
├── data_loaders/     # Loaders for common climate, EO, and health datasets
├── geospatial/       # Reprojection, raster/vector helpers, zonal stats
├── stats/            # Statistical helpers and modelling utilities
├── viz/              # Plotting and figure helpers
└── tests/            # Unit tests
```

The rule of thumb for promoting code into `shared/`: if you'd write the same function twice in two different repos, lift it here and import it.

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

### Install the code utilities (once they exist)

```bash
pip install git+https://github.com/phi-research/shared.git
```

```python
from phi_shared.data_loaders import load_era5
from phi_shared.geospatial import zonal_mean
```

Requires Python ≥ 3.10.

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
