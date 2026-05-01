# Shared — Oxford Planetary Health Informatics Lab

Shared utilities, data loaders, and helper modules used across projects in the **Oxford Planetary Health Informatics Lab (PHI Lab)**.

This repository is the common toolbox that supports our [papers](https://github.com/phi-research/papers) and [dashboards](https://github.com/phi-research/dashboards). It contains reusable code for loading climate and Earth-observation datasets, geospatial preprocessing, statistical helpers, and other utilities we re-use across studies.

---

## About the Lab

The [Planetary Health Informatics Lab](https://www.ndorms.ox.ac.uk/research/research-groups/planetary-health-informatics-1), based in the Nuffield Department of Orthopaedics, Rheumatology and Musculoskeletal Sciences (NDORMS) at the University of Oxford, is led by [Dr Sara Khalid](https://www.ndorms.ox.ac.uk/team/sara-khalid).

The lab develops open, reproducible, and policy-relevant computational tools to investigate the linkages between the environment, climate, and human health.

---

## Repository Structure

```
shared/
├── data_loaders/     # Loaders for common climate, EO, and health datasets
├── geospatial/       # Reprojection, raster/vector helpers, zonal stats
├── stats/            # Statistical helpers and modelling utilities
├── viz/              # Plotting and figure helpers
├── tests/            # Unit tests
└── README.md         # You are here
```

Modules are organised by topic so individual utilities can be imported into any paper or dashboard project.

---

## Installation

```bash
git clone https://github.com/phi-research/shared.git
cd shared
pip install -e .
```

Or install directly from GitHub:

```bash
pip install git+https://github.com/phi-research/shared.git
```

Requires Python ≥ 3.10. R utilities (where present) are documented inside their subfolders.

---

## Usage

```python
from phi_shared.data_loaders import load_era5
from phi_shared.geospatial import zonal_mean

ds = load_era5(variable="t2m", year=2024)
admin_means = zonal_mean(ds, shapefile="admin2.shp")
```

See module-level docstrings and `examples/` for more.

---

## Contributing

Internal contributions follow the lab's code-review process. External contributions are welcome via pull request — please open an issue first to discuss substantial changes.

---

## Citation

If you use this toolbox in published work, please cite the lab and link to the specific commit hash for reproducibility. A `CITATION.cff` will be added on first tagged release.

---

## Contact

- **Lab:** [Planetary Health Informatics Lab](https://www.ndorms.ox.ac.uk/research/research-groups/planetary-health-informatics-1), NDORMS, University of Oxford
- **Head of Lab:** [Dr Sara Khalid](https://www.ndorms.ox.ac.uk/team/sara-khalid)
- **GitHub:** [@phi-research](https://github.com/phi-research)
- **Email:** oxfordphi@gmail.com

---

## License

Released under the **MIT License**. See `LICENSE`.

---

_Open science for a healthier planet._
