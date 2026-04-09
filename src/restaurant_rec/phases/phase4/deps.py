from __future__ import annotations

import pandas as pd
from fastapi import Request

from restaurant_rec.config import AppConfig


def get_config(request: Request) -> AppConfig:
    """Dependency to retrieve the application config."""
    return request.app.state.config


def get_catalog(request: Request) -> pd.DataFrame:
    """Dependency to retrieve the loaded catalog DataFrame."""
    return request.app.state.catalog
