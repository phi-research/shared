"""Download AlphaEarth (Google Satellite Embedding) embeddings at given
lat/lon points.

Data source: GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL on Google Earth Engine
(https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL).
Each annual image provides a 64-dimensional embedding (bands ``A00``..``A63``)
at 10 m resolution covering 1 January – 31 December of the given year.

Authenticate once on the machine:

    earthengine authenticate

Then call from Python:

    import pandas as pd
    from phi_shared.data_loaders import download_alphaearth_embeddings

    pts = pd.read_csv("locations.csv")          # must have lat,lon columns
    df = download_alphaearth_embeddings(pts, year=2023)
    df.to_csv("alphaearth_2023.csv", index=False)
"""

from __future__ import annotations

import ee
import pandas as pd

from ._gee import ensure_initialized, points_to_feature_collection

_COLLECTION_ID = "GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL"

# AlphaEarth ships 64 embedding bands per pixel.
_N_DIMS = 64
_BAND_NAMES = [f"A{i:02d}" for i in range(_N_DIMS)]

# Native resolution of the AlphaEarth embedding image.
_ALPHAEARTH_SCALE_M = 10


def download_alphaearth_embeddings(
    locations: pd.DataFrame,
    year: int,
    *,
    chunk_size: int = 500,
    project: str | None = None,
    output_csv: str | None = None,
) -> pd.DataFrame:
    """Get the 64-D AlphaEarth embedding at each (lat, lon) point for one year.

    Args:
        locations: DataFrame with required columns ``lat`` and ``lon``. May
            include an ``id`` column; if absent the row index is used.
        year: Calendar year to fetch. AlphaEarth annual coverage starts in
            2017; check the GEE catalog for the latest available year.
        chunk_size: Number of points per Earth Engine request. Lower this
            (e.g. 100) if you hit ``Computation timed out`` errors.
        project: GEE Cloud project ID. Required for new GEE accounts.
        output_csv: If given, also writes the result to this path.

    Returns:
        Wide DataFrame with columns
        ``["id", "lat", "lon", "A00", "A01", …, "A63"]``.
    """
    if not {"lat", "lon"}.issubset(locations.columns):
        raise ValueError("`locations` must have 'lat' and 'lon' columns")

    ensure_initialized(project)

    locations = locations.reset_index(drop=True).copy()
    if "id" not in locations.columns:
        locations["id"] = locations.index.astype(str)

    annual = (
        ee.ImageCollection(_COLLECTION_ID)
        .filterDate(f"{year}-01-01", f"{year + 1}-01-01")
    )

    image_count = int(annual.size().getInfo())
    if image_count == 0:
        raise ValueError(
            f"No AlphaEarth image found for {year}. "
            "Check the GEE catalog for the available year range."
        )

    # The annual collection has one global mosaic per year; mosaic() collapses
    # any tiles into a single image so sampleRegions sees all bands.
    image = annual.mosaic().select(_BAND_NAMES)

    records: list[dict] = []
    for start in range(0, len(locations), chunk_size):
        chunk = locations.iloc[start : start + chunk_size]
        fc = points_to_feature_collection(chunk.to_dict("records"))

        sampled = image.sampleRegions(
            collection=fc,
            scale=_ALPHAEARTH_SCALE_M,
            geometries=False,
            tileScale=4,
        ).getInfo()

        for feat in sampled["features"]:
            records.append(feat["properties"])

    columns = ["id", "lat", "lon", *_BAND_NAMES]
    if not records:
        return pd.DataFrame(columns=columns)

    out = pd.DataFrame.from_records(records)
    # Reorder so id/lat/lon come first; keep only the embedding bands that
    # were actually returned (some may be missing for points outside coverage).
    band_cols = [c for c in _BAND_NAMES if c in out.columns]
    out = out[["id", "lat", "lon", *band_cols]]

    if output_csv:
        out.to_csv(output_csv, index=False)

    return out
