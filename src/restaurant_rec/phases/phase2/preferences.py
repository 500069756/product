from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator

from restaurant_rec.phases.phase1.transform import collapse_spaces, parse_cuisine_list


class UserPreferences(BaseModel):
    """
    API / domain model for recommendation input (aligns with POST /api/v1/recommend).
    """

    location: str = Field(min_length=1, max_length=200)
    locality: str = Field(min_length=1, max_length=200)
    budget_max_inr: float = Field(gt=0, le=50000)
    cuisine: list[str] = Field(min_length=1)
    min_rating: float = Field(ge=0, le=5)
    extras: str | None = Field(default=None, max_length=500)

    @field_validator("location")
    @classmethod
    def strip_location(cls, v: str) -> str:
        t = collapse_spaces(v)
        if not t:
            raise ValueError("location cannot be empty")
        return t

    @field_validator("locality")
    @classmethod
    def strip_locality(cls, v: str) -> str:
        t = collapse_spaces(v)
        if not t:
            raise ValueError("locality cannot be empty")
        return t

    @field_validator("cuisine", mode="before")
    @classmethod
    def normalize_cuisine(cls, v: Any) -> list[str]:
        if v is None:
            raise ValueError("cuisine is required")
        if isinstance(v, str):
            parts = parse_cuisine_list(v)
            if parts:
                return parts
            t = collapse_spaces(v)
            if not t:
                raise ValueError("cuisine cannot be empty")
            return [t]
        if isinstance(v, list):
            out: list[str] = []
            for item in v:
                if item is None:
                    continue
                t = collapse_spaces(str(item))
                if t:
                    out.append(t)
            return out
        raise TypeError("cuisine must be a string or list of strings")

    @model_validator(mode="after")
    def cuisine_not_empty(self) -> UserPreferences:
        if not self.cuisine:
            raise ValueError("cuisine must contain at least one non-empty value")
        return self

    @field_validator("extras")
    @classmethod
    def strip_extras(cls, v: str | None) -> str | None:
        if v is None:
            return None
        t = collapse_spaces(v)
        return t if t else None
