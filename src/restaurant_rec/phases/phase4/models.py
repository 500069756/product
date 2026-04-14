from __future__ import annotations

from pydantic import BaseModel, Field

class RecommendItem(BaseModel):
    id: str
    name: str | None = None
    cuisines: list[str] = Field(default_factory=list)
    rating: float | None = None
    cost_for_two: float | None = None
    locality: str | None = None
    explanation: str | None = None
    rank: int | None = None

class RecommendMeta(BaseModel):
    prompt_version: str | None = None
    degraded: bool = False
    relax_applied: bool = False
    empty_reason: str | None = None

class RecommendResponse(BaseModel):
    items: list[RecommendItem] = Field(default_factory=list)
    summary: str = ""
    meta: RecommendMeta = Field(default_factory=RecommendMeta)

class LocalityResponse(BaseModel):
    localities: list[str] = Field(default_factory=list)

class LocationResponse(BaseModel):
    locations: list[str] = Field(default_factory=list)

class DatasetMetaResponse(BaseModel):
    cities: list[str] = Field(default_factory=list)
    localities_by_city: dict[str, list[str]] = Field(default_factory=dict)
    cuisines: list[str] = Field(default_factory=list)
    min_budget: float = 0.0
    max_budget: float = 0.0
    min_rating: float = 0.0
    max_rating: float = 5.0
