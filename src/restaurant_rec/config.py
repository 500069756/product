from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class PathsConfig(BaseModel):
    processed_catalog: str = "data/processed/restaurants.parquet"
    raw_snapshot: str | None = None


class DatasetConfig(BaseModel):
    huggingface_id: str = "ManikaSaini/zomato-restaurant-recommendation"
    split: str = "train"


class FilterConfig(BaseModel):
    max_shortlist_candidates: int = 40
    min_rating_relax_enabled: bool = False
    min_rating_relax_delta: float = 0.5


class LlmConfig(BaseModel):
    provider: str = "groq"
    model: str = "llama-3.3-70b-versatile"
    temperature: float = 0.3
    max_tokens: int = 2048
    request_timeout_seconds: int = 60
    prompt_version: str = "v1"
    display_top_k: int = 5


class ApiConfig(BaseModel):
    cors_origins: list[str] = Field(default_factory=list)


class AppConfig(BaseModel):
    paths: PathsConfig = Field(default_factory=PathsConfig)
    dataset: DatasetConfig = Field(default_factory=DatasetConfig)
    filter: FilterConfig = Field(default_factory=FilterConfig)
    llm: LlmConfig = Field(default_factory=LlmConfig)
    api: ApiConfig = Field(default_factory=ApiConfig)


def load_config(path: str | Path | None = None) -> AppConfig:
    """Load YAML config from path, or default `config.yaml` next to cwd."""
    if path is None:
        path = Path("config.yaml")
    else:
        path = Path(path)
    if not path.is_file():
        return AppConfig()
    data: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return AppConfig.model_validate(data)


def resolve_path(config: AppConfig, key: str = "processed_catalog") -> Path:
    """Resolve a path from `config.paths` relative to cwd."""
    rel = getattr(config.paths, key)
    if rel is None:
        raise ValueError(f"paths.{key} is not set")
    return Path(rel)
