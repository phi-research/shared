# Shared — Oxford Planetary Health Informatics Lab

The lab's **shared resources** repository. Two top-level folders, two clear purposes:

| Folder | What it's for |
|--------|---------------|
| 🧰 [`code_utilities/`](code_utilities) | Reusable Python code (the `phi_shared` package — Earth-Engine-backed data loaders for ERA5, CHIRPS, MODIS NDVI, VIIRS nightlights, AlphaEarth) imported by our papers and dashboards. |
| 📅 [`lab_resources/`](lab_resources) | Living documents the whole lab uses — currently the conference deadlines tracker. |

Click into either folder for full details, install instructions, and usage examples.

---

## About the Lab

The [Planetary Health Informatics Lab](https://www.ndorms.ox.ac.uk/research/research-groups/planetary-health-informatics-1), based in NDORMS at the University of Oxford, is led by [Dr Sara Khalid](https://www.ndorms.ox.ac.uk/team/sara-khalid). Code in this repo supports our flagship platform [TerraHealth](https://www.terrahealth.net/) ([repo](https://github.com/phi-research/terrahealth)) along with the lab's [papers](https://github.com/phi-research/papers) and [dashboards](https://github.com/phi-research/dashboards).

---

## Quick Start

### Install the code utilities

```bash
git clone https://github.com/phi-research/shared.git
cd shared/code_utilities
pip install -e .
```

Or directly from GitHub (without cloning):

```bash
pip install "git+https://github.com/phi-research/shared.git#subdirectory=code_utilities"
```

Requires Python ≥ 3.10. First-time Earth Engine setup:

```bash
earthengine authenticate
```

See [`code_utilities/README.md`](code_utilities/README.md) for full API details.

### Edit the conference tracker

```bash
git pull                                          # always pull first
# open lab_resources/PHI Conference Tracker.xlsx
git add lab_resources/"PHI Conference Tracker.xlsx"
git commit -m "Update conference tracker: <what changed>"
git push
```

See [`lab_resources/README.md`](lab_resources/README.md) for the full workflow and merge-conflict notes.

---

## Contributing

- **Code:** open an issue first for substantial changes; PRs welcome.
- **Lab documents:** push directly to `main` — these are living docs, not code.

---

## Contact

- **Lab:** [Planetary Health Informatics Lab](https://www.ndorms.ox.ac.uk/research/research-groups/planetary-health-informatics-1), NDORMS, University of Oxford
- **Head of Lab:** [Dr Sara Khalid](https://www.ndorms.ox.ac.uk/team/sara-khalid)
- **GitHub:** [@phi-research](https://github.com/phi-research)
- **Email:** orms1036@ox.ac.uk

---

## License

Code in this repository is released under the **MIT License** (see `LICENSE`). Lab resources (e.g. the conference tracker) are internal documents — please don't redistribute outside the lab without checking with the team.

---

_Open science for a healthier planet._
