from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = frozenset(
    {
        "id",
        "name",
        "city",
        "locality",
        "cuisines",
        "rating",
        "cost_for_two",
        "votes",
    }
)


def load_catalog(path: str | Path) -> pd.DataFrame:
    """
    Load canonical Parquet from Phase 1 into a DataFrame.

    Raises ValueError if required columns are missing.
    """
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Catalog not found: {p}")
    df = pd.read_parquet(p)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Catalog missing required columns: {sorted(missing)}")
    return df
