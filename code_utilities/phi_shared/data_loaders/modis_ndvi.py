"""Download MODIS NDVI at given lat/lon points.

Data source: MODIS/061/MOD13Q1 on Google Earth Engine
(https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1).
16-day Vegetation Indices composite at 250 m resolution, available from
2000-02-18 onwards. The native ``NDVI`` band is stored as int16 with a scale
factor of 0.0001; this loader returns the rescaled value in the conventional
[-1, 1] range.

Authenticate once on the machine:

    earthengine authenticate

Then call from Python:

    import pandas as pd
    from phi_shared.data_loaders import download_modis_ndvi

    pts = pd.read_csv("locations.csv")          # must have lat,lon columns
    df = download_modis_ndvi(pts, "2024-01-01", "2025-01-01")
    df.to_csv("modis_ndvi.csv", index=False)
"""

from __future__ import annotations

import ee
import pandas as pd

from ._gee import ensure_initialized, points_to_feature_collection

_COLLECTION_ID = "MODIS/061/MOD13Q1"
_BAND = "NDVI"
_SCALE_FACTOR = 0.0001       # NDVI = stored value × 0.0001
_NDVI_SCALE_M = 250          # native pixel size


def download_modis_ndvi(
    locations: pd.DataFrame,
    start_date: str,
    end_date: str,
    *,
    aggregation: str = "composite",
    chunk_size: int = 500,
    project: str | None = None,
    output_csv: str | None = None,
) -> pd.DataFrame:
    """Download MODIS NDVI for each (lat, lon) point.

    Args:
        locations: DataFrame with required columns ``lat`` and ``lon``. May
            include an ``id`` column; if absent the row index is used.
        start_date: Inclusive start date as ``"YYYY-MM-DD"``.
        end_date:   Exclusive end date   as ``"YYYY-MM-DD"``.
        aggregation: How to summarise the underlying 16-day composites:
            ``"composite"`` (default) – one row per (point, composite-date),
            ``"monthly"``  – mean NDVI per (point, month),
            ``"annual"``   – mean NDVI per (point, year),
            ``"mean"``     – single per-point mean over the window.
        chunk_size: Number of points per Earth Engine request. Lower this
            (e.g. 100) if you hit ``Computation timed out`` errors.
        project: GEE Cloud project ID (the ``ee-...`` slug). Required for
            new GEE accounts; optional for legacy ones.
        output_csv: If given, also writes the result to this path.

    Returns:
        For ``aggregation="composite"``: ``[id, lat, lon, date, ndvi]``
        For ``aggregation="monthly"``:   ``[id, lat, lon, month, ndvi]``
            (``month`` is YYYY-MM-01)
        For ``aggregation="annual"``:    ``[id, lat, lon, year, ndvi]``
        For ``aggregation="mean"``:      ``[id, lat, lon, ndvi]``

    Note:
        For quality-filtered NDVI use the ``SummaryQA`` band on the source
        collection (0 = good, 1 = marginal, 2 = snow/ice, 3 = cloudy) before
        adapting this loader.
    """
    if not {"lat", "lon"}.issubset(locations.columns):
        raise ValueError("`locations` must have 'lat' and 'lon' columns")
    if aggregation not in {"composite", "monthly", "annual", "mean"}:
        raise ValueError(
            "aggregation must be 'composite', 'monthly', 'annual', or 'mean'"
        )

    ensure_initialized(project)

    locations = locations.reset_index(drop=True).copy()
    if "id" not in locations.columns:
        locations["id"] = locations.index.astype(str)

    composites = _sample_composites(locations, start_date, end_date, chunk_size)

    if aggregation == "composite":
        out = composites
    elif aggregation == "monthly":
        out = (
            composites.assign(month=lambda d: d["date"].values.astype("datetime64[M]"))
            .groupby(["id", "lat", "lon", "month"], as_index=False)["ndvi"]
            .mean()
            .sort_values(["id", "month"])
            .reset_index(drop=True)
        )
    elif aggregation == "annual":
        out = (
            composites.assign(year=lambda d: d["date"].dt.year)
            .groupby(["id", "lat", "lon", "year"], as_index=False)["ndvi"]
            .mean()
            .sort_values(["id", "year"])
            .reset_index(drop=True)
        )
    else:  # mean
        out = (
            composites.groupby(["id", "lat", "lon"], as_index=False)["ndvi"]
            .mean()
            .sort_values("id")
            .reset_index(drop=True)
        )

    if output_csv:
        out.to_csv(output_csv, index=False)

    return out


def _sample_composites(
    locations: pd.DataFrame,
    start_date: str,
    end_date: str,
    chunk_size: int,
) -> pd.DataFrame:
    """Return one row per (point, 16-day composite) over [start_date, end_date)."""
    # Stack the 16-day composites into one multi-band image for batch sampling.
    # MOD13Q1 system:index uses underscores ("2024_06_01"), so band names
    # come out as "2024_06_01_NDVI".
    stacked = (
        ee.ImageCollection(_COLLECTION_ID)
        .filterDate(start_date, end_date)
        .select(_BAND)
        .toBands()
    )

    suffix = f"_{_BAND}"  # "_NDVI"
    records: list[dict] = []

    for start in range(0, len(locations), chunk_size):
        chunk = locations.iloc[start : start + chunk_size]
        fc = points_to_feature_collection(chunk.to_dict("records"))

        sampled = stacked.sampleRegions(
            collection=fc,
            scale=_NDVI_SCALE_M,
            geometries=False,
            tileScale=4,
        ).getInfo()

        for feat in sampled["features"]:
            props = feat["properties"]
            for key, value in props.items():
                if key in {"id", "lat", "lon"} or value is None:
                    continue
                if not key.endswith(suffix):
                    continue
                date_token = key[: -len(suffix)].replace("_", "")
                if len(date_token) != 8 or not date_token.isdigit():
                    continue
                records.append(
                    {
                        "id": props["id"],
                        "lat": props["lat"],
                        "lon": props["lon"],
                        "date": pd.to_datetime(date_token, format="%Y%m%d"),
                        "ndvi": float(value) * _SCALE_FACTOR,
                    }
                )

    columns = ["id", "lat", "lon", "date", "ndvi"]
    if not records:
        return pd.DataFrame(columns=columns)
    return (
        pd.DataFrame.from_records(records, columns=columns)
        .sort_values(["id", "date"])
        .reset_index(drop=True)
    )
