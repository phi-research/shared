"""Data loaders that fetch external climate, Earth-observation, and embedding
data sources for use in lab papers and dashboards.

Public entry points:
    download_era5_temperature       — daily 2 m air temperature from ERA5-Land
    download_alphaearth_embeddings  — 64-D AlphaEarth annual satellite embeddings
"""

from .era5 import download_era5_temperature
from .alphaearth import download_alphaearth_embeddings

__all__ = [
    "download_era5_temperature",
    "download_alphaearth_embeddings",
]
