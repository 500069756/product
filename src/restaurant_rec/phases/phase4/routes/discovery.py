from __future__ import annotations

from typing import Any

import pandas as pd
from fastapi import APIRouter, Depends

from restaurant_rec.phases.phase4.deps import get_catalog
from restaurant_rec.phases.phase4.models import LocalityResponse, LocationResponse

router = APIRouter(prefix="/api/v1", tags=["Discovery"])


@router.get("/localities", response_model=LocalityResponse)
def get_localities(catalog: pd.DataFrame = Depends(get_catalog)) -> Any:
    """Return a list of distinct, non-null localities sorted alphabetically."""
    if "locality" not in catalog.columns:
        return LocalityResponse(localities=[])
    s = catalog["locality"].dropna().unique()
    localities = sorted([str(x).strip() for x in s if str(x).strip()])
    return LocalityResponse(localities=localities)


@router.get("/locations", response_model=LocationResponse)
def get_locations(catalog: pd.DataFrame = Depends(get_catalog)) -> Any:
    """Return a list of distinct, non-null cities (locations) sorted alphabetically."""
    if "city" not in catalog.columns:
        return LocationResponse(locations=[])
    s = catalog["city"].dropna().unique()
    locations = sorted([str(x).strip() for x in s if str(x).strip()])
    return LocationResponse(locations=locations)
