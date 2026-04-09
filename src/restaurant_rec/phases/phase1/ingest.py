from __future__ import annotations

import pandas as pd
from datasets import Dataset, load_dataset

from restaurant_rec.config import AppConfig
from restaurant_rec.phases.phase1.columns import REQUIRED_RAW_COLUMNS


def load_hf_dataset(config: AppConfig) -> Dataset:
    ds = load_dataset(
        config.dataset.huggingface_id,
        split=config.dataset.split,
    )
    missing = [c for c in REQUIRED_RAW_COLUMNS if c not in ds.column_names]
    if missing:
        raise ValueError(
            f"Dataset missing expected columns {missing}. "
            f"Found: {ds.column_names}"
        )
    return ds


def dataset_to_dataframe(ds: Dataset) -> pd.DataFrame:
    return ds.to_pandas()
