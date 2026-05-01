"""Helpers shared by the Earth-Engine-backed data loaders."""

from __future__ import annotations

import ee


def ensure_initialized(project: str | None = None) -> None:
    """Initialise the Earth Engine API if it isn't already.

    The first time you use these loaders on a machine you must authenticate
    once at the shell:

        earthengine authenticate

    New GEE Cloud projects require the `project` argument; pass your
    project ID (the `ee-...` slug from https://code.earthengine.google.com/).
    """
    try:
        # Cheap server-side call. If the API is already live this returns
        # quickly; if it is not, it raises and we fall through to Initialize.
        ee.Number(1).getInfo()
        return
    except Exception:
        pass

    try:
        if project:
            ee.Initialize(project=project)
        else:
            ee.Initialize()
    except Exception as exc:  # pragma: no cover - environment-dependent
        raise RuntimeError(
            "Earth Engine could not be initialised. From a shell, run:\n"
            "    earthengine authenticate\n"
            "Then pass your GEE Cloud project via `project='your-project-id'` "
            "(see https://code.earthengine.google.com/).\n"
            f"Original error: {exc}"
        ) from exc


def points_to_feature_collection(
    rows: "list[dict]",
) -> ee.FeatureCollection:
    """Build an `ee.FeatureCollection` from a list of dicts with lat/lon/id.

    Each row must contain 'lat' (float), 'lon' (float), and 'id' (str).
    """
    features = [
        ee.Feature(
            ee.Geometry.Point([float(r["lon"]), float(r["lat"])]),
            {"id": str(r["id"]), "lat": float(r["lat"]), "lon": float(r["lon"])},
        )
        for r in rows
    ]
    return ee.FeatureCollection(features)
