from __future__ import annotations

from pydantic import BaseModel, Field


class LlmRecommendationItem(BaseModel):
    restaurant_id: str
    rank: int = Field(ge=1)
    explanation: str = Field(max_length=2000)


class LlmRecommendationResponse(BaseModel):
    summary: str = ""
    recommendations: list[LlmRecommendationItem] = Field(default_factory=list)
