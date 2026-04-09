from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class RestaurantRecord(BaseModel):
    """Canonical restaurant row for filter, LLM prompt, and API (Phase 2+)."""

    id: str
    name: str
    city: str | None = None
    locality: str | None = None
    cuisines: list[str] = Field(default_factory=list)
    rating: float | None = None
    cost_for_two: float | None = None
    votes: int | None = None
    address: str | None = None
    raw_features: str | None = None

    def model_dump_parquet_row(self) -> dict[str, Any]:
        """Flat dict suitable for pandas/pyarrow (lists supported)."""
        return {
            "id": self.id,
            "name": self.name,
            "city": self.city,
            "locality": self.locality,
            "cuisines": self.cuisines,
            "rating": self.rating,
            "cost_for_two": self.cost_for_two,
            "votes": self.votes,
            "address": self.address,
            "raw_features": self.raw_features,
        }
