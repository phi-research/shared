"""Download ERA5-Land 2 m air temperature at given lat/lon points.

Data source: ECMWF/ERA5_LAND/DAILY_AGGR on Google Earth Engine
(https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR).
ERA5 is reanalysis data; values are distributed in Kelvin and we convert
to Celsius by default.

Authenticate once on the machine:

    earthengine authenticate

Then call from Python:

    import pandas as pd
    from phi_shared.data_loaders import download_era5_temperature

    pts = pd.DataFrame({
        "id":  ["oxford", "london"],
        "lat": [51.7520,  51.5074],
        "lon": [-1.2577, -0.1278],
    })
    df = download_era5_temperature(pts, "2024-06-01", "2024-06-08")
"""

from __future__ import annotations

import ee
import pandas as pd

from ._gee import ensure_initialized, points_to_feature_collection

_COLLECTION_ID = "ECMWF/ERA5_LAND/DAILY_AGGR"

# ERA5-Land native resolution at the equator (~0.1° ≈ 11.132 km).
_ERA5_LAND_SCALE_M = 11132


def download_era5_temperature(
    locations: pd.DataFrame,
    start_date: str,
    end_date: str,
    *,
    band: str = "temperature_2m",
    convert_to_celsius: bool = True,
    chunk_size: int = 500,
    project: str | None = None,
    output_csv: str | None = None,
) -> pd.DataFrame:
    """Download daily ERA5-Land temperature for each (lat, lon) point.

    Args:
        locations: DataFrame with required columns ``lat`` and ``lon``. May
            include an ``id`` column; if absent the row index is used.
        start_date: Inclusive start date as ``"YYYY-MM-DD"``.
        end_date:   Exclusive end date   as ``"YYYY-MM-DD"``.
        band: ERA5-Land DAILY_AGGR band to extract. Useful options:
            ``"temperature_2m"`` (mean), ``"temperature_2m_min"``,
            ``"temperature_2m_max"``. Defaults to the daily mean.
        convert_to_celsius: If True (default), convert from Kelvin to Celsius.
        chunk_size: Number of points per Earth Engine request. Lower this
            (e.g. 100) if you hit ``Computation timed out`` errors.
        project: GEE Cloud project ID (the ``ee-...`` slug). Required for
            new GEE accounts; optional for legacy ones.
        output_csv: If given, also writes the result to this path.

    Returns:
        Long-format DataFrame with columns
        ``["id", "lat", "lon", "date", <band>]`` sorted by id then date.
    """
    if not {"lat", "lon"}.issubset(locations.columns):
        raise ValueError("`locations` must have 'lat' and 'lon' columns")

    ensure_initialized(project)

    locations = locations.reset_index(drop=True).copy()
    if "id" not in locations.columns:
        locations["id"] = locations.index.astype(str)

    # Stack the daily images into a single multi-band image so we can
    # sample every date for a chunk of points in one request. Band names
    # come out as "<YYYYMMDD>_<band>" (e.g. "20240601_temperature_2m").
    stacked = (
        ee.ImageCollection(_COLLECTION_ID)
        .filterDate(start_date, end_date)
        .select(band)
        .toBands()
    )

    records: list[dict] = []
    for start in range(0, len(locations), chunk_size):
        chunk = locations.iloc[start : start + chunk_size]
        fc = points_to_feature_collection(chunk.to_dict("records"))

        sampled = stacked.sampleRegions(
            collection=fc,
            scale=_ERA5_LAND_SCALE_M,
            geometries=False,
            tileScale=4,
        ).getInfo()

        for feat in sampled["features"]:
            props = feat["properties"]
            for key, value in props.items():
                if key in {"id", "lat", "lon"} or value is None:
                    continue
                # key looks like "20240601_temperature_2m"
                date_token = key.split("_", 1)[0]
                if len(date_token) != 8 or not date_token.isdigit():
                    continue
                temp = float(value)
                if convert_to_celsius:
                    temp -= 273.15
                records.append(
                    {
                        "id": props["id"],
                        "lat": props["lat"],
                        "lon": props["lon"],
                        "date": pd.to_datetime(date_token, format="%Y%m%d"),
                        band: temp,
                    }
                )

    columns = ["id", "lat", "lon", "date", band]
    if not records:
        out = pd.DataFrame(columns=columns)
    else:
        out = (
            pd.DataFrame.from_records(records, columns=columns)
            .sort_values(["id", "date"])
            .reset_index(drop=True)
        )

    if output_csv:
        out.to_csv(output_csv, index=False)

    return out
