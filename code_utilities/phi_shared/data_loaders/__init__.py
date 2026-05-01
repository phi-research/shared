"""Data loaders that fetch external climate, Earth-observation, and embedding
data sources for use in lab papers and dashboards.

Public entry points:
    download_era5_temperature       — daily 2 m air temperature from ERA5-Land
    download_chirps_rainfall        — daily/monthly/total rainfall from CHIRPS
    download_modis_ndvi             — 16-day MODIS NDVI (250 m), with monthly/annual aggregation
    download_viirs_nightlights      — monthly VIIRS DNB nightlights, with annual aggregation
    download_alphaearth_embeddings  — 64-D AlphaEarth annual satellite embeddings
"""

from .era5 import download_era5_temperature
from .chirps import download_chirps_rainfall
from .modis_ndvi import download_modis_ndvi
from .viirs_nightlights import download_viirs_nightlights
from .alphaearth import download_alphaearth_embeddings

__all__ = [
    "download_era5_temperature",
    "download_chirps_rainfall",
    "download_modis_ndvi",
    "download_viirs_nightlights",
    "download_alphaearth_embeddings",
]
