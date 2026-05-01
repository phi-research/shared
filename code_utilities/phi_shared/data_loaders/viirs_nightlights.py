"""Download VIIRS DNB nightlights at given lat/lon points.

Data source: NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG on Google Earth Engine
(https://developers.google.com/earth-engine/datasets/catalog/NOAA_VIIRS_DNB_MONTHLY_V1_VCMSLCFG).
Monthly stray-light-corrected average radiance from the Suomi-NPP VIIRS
Day/Night Band, in nW/cm²/sr at ~463 m. Coverage starts 2014-01.
For pre-2014 nightlights use the DMSP-OLS series instead.

Authenticate once on the machine:

    earthengine authenticate

Then call from Python:

    import pandas as pd
    from phi_shared.data_loaders import download_viirs_nightlights

    pts = pd.read_csv("locations.csv")          # must have lat,lon columns
    df = download_viirs_nightlights(pts, "2023-01-01", "2024-01-01")
    df.to_csv("viirs_nightlights.csv", index=False)
"""

from __future__ import annotations

import ee
import pandas as pd

from ._gee import ensure_initialized, points_to_feature_collection

_COLLECTION_ID = "NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG"
_BAND = "avg_rad"
_VIIRS_SCALE_M = 463       # native pixel size (15 arc-seconds ≈ 463 m)


def download_viirs_nightlights(
    locations: pd.DataFrame,
    start_date: str,
    end_date: str,
    *,
    aggregation: str = "monthly",
    chunk_size: int = 500,
    project: str | None = None,
    output_csv: str | None = None,
) -> pd.DataFrame:
    """Download VIIRS monthly nightlights for each (lat, lon) point.

    Args:
        locations: DataFrame with required columns ``lat`` and ``lon``. May
            include an ``id`` column; if absent the row index is used.
        start_date: Inclusive start date as ``"YYYY-MM-DD"`` (>= 2014-01-01).
        end_date:   Exclusive end date   as ``"YYYY-MM-DD"``.
        aggregation: How to summarise the underlying monthly composites:
            ``"monthly"`` (default) – one row per (point, month),
            ``"annual"``  – mean radiance per (point, year),
            ``"mean"``    – single per-point mean over the window.
            (``avg_rad`` is already a mean radiance, so summation is not
            meaningful — we always take the mean across composites.)
        chunk_size: Number of points per Earth Engine request. Lower this
            (e.g. 100) if you hit ``Computation timed out`` errors.
        project: GEE Cloud project ID (the ``ee-...`` slug). Required for
            new GEE accounts; optional for legacy ones.
        output_csv: If given, also writes the result to this path.

    Returns:
        For ``aggregation="monthly"``: ``[id, lat, lon, month, avg_rad]``
            (``month`` is YYYY-MM-01; ``avg_rad`` is in nW/cm²/sr)
        For ``aggregation="annual"``:  ``[id, lat, lon, year, avg_rad]``
        For ``aggregation="mean"``:    ``[id, lat, lon, avg_rad]``
    """
    if not {"lat", "lon"}.issubset(locations.columns):
        raise ValueError("`locations` must have 'lat' and 'lon' columns")
    if aggregation not in {"monthly", "annual", "mean"}:
        raise ValueError("aggregation must be 'monthly', 'annual', or 'mean'")

    ensure_initialized(project)

    locations = locations.reset_index(drop=True).copy()
    if "id" not in locations.columns:
        locations["id"] = locations.index.astype(str)

    monthly = _sample_monthly(locations, start_date, end_date, chunk_size)

    if aggregation == "monthly":
        out = monthly
    elif aggregation == "annual":
        out = (
            monthly.assign(year=lambda d: d["month"].dt.year)
            .groupby(["id", "lat", "lon", "year"], as_index=False)["avg_rad"]
            .mean()
            .sort_values(["id", "year"])
            .reset_index(drop=True)
        )
    else:  # mean
        out = (
            monthly.groupby(["id", "lat", "lon"], as_index=False)["avg_rad"]
            .mean()
            .sort_values("id")
            .reset_index(drop=True)
        )

    if output_csv:
        out.to_csv(output_csv, index=False)

    return out


def _sample_monthly(
    locations: pd.DataFrame,
    start_date: str,
    end_date: str,
    chunk_size: int,
) -> pd.DataFrame:
    """Return one row per (point, month) over [start_date, end_date)."""
    # Stack the monthly composites into one multi-band image for batch
    # sampling. VIIRS MONTHLY_V1 system:index is the first day of the
    # month formatted YYYYMMDD, so band names come out as
    # "20240601_avg_rad".
    stacked = (
        ee.ImageCollection(_COLLECTION_ID)
        .filterDate(start_date, end_date)
        .select(_BAND)
        .toBands()
    )

    suffix = f"_{_BAND}"  # "_avg_rad"
    records: list[dict] = []

    for start in range(0, len(locations), chunk_size):
        chunk = locations.iloc[start : start + chunk_size]
        fc = points_to_feature_collection(chunk.to_dict("records"))

        sampled = stacked.sampleRegions(
            collection=fc,
            scale=_VIIRS_SCALE_M,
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
                        "month": pd.to_datetime(date_token, format="%Y%m%d"),
                        "avg_rad": float(value),
                    }
                )

    columns = ["id", "lat", "lon", "month", "avg_rad"]
    if not records:
        return pd.DataFrame(columns=columns)
    return (
        pd.DataFrame.from_records(records, columns=columns)
        .sort_values(["id", "month"])
        .reset_index(drop=True)
    )
