from __future__ import annotations

from typing import Any

import pandas as pd
from fastapi import APIRouter, Depends

from restaurant_rec.phases.phase4.deps import get_catalog
from restaurant_rec.phases.phase4.models import LocalityResponse, LocationResponse

router = APIRouter(prefix="/api/v1", tags=["Discovery"])


@router.get("/localities", response_model=LocalityResponse)
def get_localities(
    city: str | None = None,
    catalog: pd.DataFrame = Depends(get_catalog)
) -> Any:
    """Return a list of distinct localities, optionally filtered by city."""
    if "locality" not in catalog.columns:
        return LocalityResponse(localities=[])
    
    df = catalog
    if city and "city" in catalog.columns:
        df = catalog[catalog["city"].str.casefold() == city.casefold()]
        
    s = df["locality"].dropna().unique()
    localities = sorted([str(x).strip() for x in s if str(x).strip()])
    return LocalityResponse(localities=localities)


@router.get("/locations", response_model=LocationResponse)
def get_locations(catalog: pd.DataFrame = Depends(get_catalog)) -> Any:
    """Return a list of distinct, non-null cities (locations) sorted alphabetically."""
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"Catalog columns: {list(catalog.columns)}")
    logger.info(f"Catalog shape: {catalog.shape}")
    
    if "city" not in catalog.columns:
        logger.error("City column not found in catalog")
        return LocationResponse(locations=[])
    
    # Check for null values
    non_null_cities = catalog["city"].dropna()
    logger.info(f"Non-null cities count: {len(non_null_cities)}")
    
    if len(non_null_cities) == 0:
        logger.error("All city values are null")
        return LocationResponse(locations=[])
    
    s = non_null_cities.unique()
    locations = sorted([str(x).strip() for x in s if str(x).strip()])
    logger.info(f"Found {len(locations)} unique cities")
    return LocationResponse(locations=locations)
