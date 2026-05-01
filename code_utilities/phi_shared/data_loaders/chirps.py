"""Download CHIRPS daily rainfall at given lat/lon points.

Data source: UCSB-CHG/CHIRPS/DAILY on Google Earth Engine
(https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY).
CHIRPS is a quasi-global, ~5 km, daily precipitation product produced by the
Climate Hazards Center at UC Santa Barbara, widely used for malaria, drought,
and agricultural studies. The single band ``precipitation`` is in mm/day.

Authenticate once on the machine:

    earthengine authenticate

Then call from Python:

    import pandas as pd
    from phi_shared.data_loaders import download_chirps_rainfall

    pts = pd.read_csv("locations.csv")          # must have lat,lon columns
    df = download_chirps_rainfall(pts, "2024-06-01", "2024-07-01")
    df.to_csv("chirps_rainfall.csv", index=False)
"""

from __future__ import annotations

import ee
import pandas as pd

from ._gee import ensure_initialized, points_to_feature_collection

_COLLECTION_ID = "UCSB-CHG/CHIRPS/DAILY"
_BAND = "precipitation"

# CHIRPS native resolution at the equator (~0.05° ≈ 5566 m).
_CHIRPS_SCALE_M = 5566


def download_chirps_rainfall(
    locations: pd.DataFrame,
    start_date: str,
    end_date: str,
    *,
    aggregation: str = "daily",
    chunk_size: int = 500,
    project: str | None = None,
    output_csv: str | None = None,
) -> pd.DataFrame:
    """Download CHIRPS rainfall for each (lat, lon) point.

    Args:
        locations: DataFrame with required columns ``lat`` and ``lon``. May
            include an ``id`` column; if absent the row index is used.
        start_date: Inclusive start date as ``"YYYY-MM-DD"``.
        end_date:   Exclusive end date   as ``"YYYY-MM-DD"``.
        aggregation: ``"daily"`` returns one row per (point, day);
            ``"monthly"`` sums daily values into per-(point, month) totals;
            ``"total"`` returns a single per-point total over the window.
        chunk_size: Number of points per Earth Engine request. Lower this
            (e.g. 100) if you hit ``Computation timed out`` errors.
        project: GEE Cloud project ID (the ``ee-...`` slug). Required for
            new GEE accounts; optional for legacy ones.
        output_csv: If given, also writes the result to this path.

    Returns:
        For ``aggregation="daily"``:   long-format DataFrame
            ``[id, lat, lon, date, precipitation_mm]``
        For ``aggregation="monthly"``: long-format DataFrame
            ``[id, lat, lon, month, precipitation_mm]`` (month is YYYY-MM-01)
        For ``aggregation="total"``:   wide DataFrame
            ``[id, lat, lon, precipitation_mm]``
    """
    if not {"lat", "lon"}.issubset(locations.columns):
        raise ValueError("`locations` must have 'lat' and 'lon' columns")
    if aggregation not in {"daily", "monthly", "total"}:
        raise ValueError("aggregation must be 'daily', 'monthly', or 'total'")

    ensure_initialized(project)

    locations = locations.reset_index(drop=True).copy()
    if "id" not in locations.columns:
        locations["id"] = locations.index.astype(str)

    daily_long = _sample_daily(locations, start_date, end_date, chunk_size)

    if aggregation == "daily":
        out = daily_long
    elif aggregation == "monthly":
        out = (
            daily_long.assign(month=lambda d: d["date"].values.astype("datetime64[M]"))
            .groupby(["id", "lat", "lon", "month"], as_index=False)["precipitation_mm"]
            .sum()
            .sort_values(["id", "month"])
            .reset_index(drop=True)
        )
    else:  # total
        out = (
            daily_long.groupby(["id", "lat", "lon"], as_index=False)["precipitation_mm"]
            .sum()
            .sort_values("id")
            .reset_index(drop=True)
        )

    if output_csv:
        out.to_csv(output_csv, index=False)

    return out


def _sample_daily(
    locations: pd.DataFrame,
    start_date: str,
    end_date: str,
    chunk_size: int,
) -> pd.DataFrame:
    """Return one row per (point, day) over [start_date, end_date)."""
    # Stack the daily images into one multi-band image so we can sample
    # every date for a chunk of points in one Earth Engine request. Band
    # names come out as "<YYYYMMDD>_precipitation".
    stacked = (
        ee.ImageCollection(_COLLECTION_ID)
        .filterDate(start_date, end_date)
        .select(_BAND)
        .toBands()
    )

    records: list[dict] = []
    for start in range(0, len(locations), chunk_size):
        chunk = locations.iloc[start : start + chunk_size]
        fc = points_to_feature_collection(chunk.to_dict("records"))

        sampled = stacked.sampleRegions(
            collection=fc,
            scale=_CHIRPS_SCALE_M,
            geometries=False,
            tileScale=4,
        ).getInfo()

        for feat in sampled["features"]:
            props = feat["properties"]
            for key, value in props.items():
                if key in {"id", "lat", "lon"} or value is None:
                    continue
                date_token = key.split("_", 1)[0]
                if len(date_token) != 8 or not date_token.isdigit():
                    continue
                records.append(
                    {
                        "id": props["id"],
                        "lat": props["lat"],
                        "lon": props["lon"],
                        "date": pd.to_datetime(date_token, format="%Y%m%d"),
                        "precipitation_mm": float(value),
                    }
                )

    columns = ["id", "lat", "lon", "date", "precipitation_mm"]
    if not records:
        return pd.DataFrame(columns=columns)
    return (
        pd.DataFrame.from_records(records, columns=columns)
        .sort_values(["id", "date"])
        .reset_index(drop=True)
    )
