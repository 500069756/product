from __future__ import annotations

import json
from typing import Any

import pandas as pd

from restaurant_rec.config import LlmConfig
from restaurant_rec.phases.phase2.preferences import UserPreferences
from restaurant_rec.phases.phase3.groq_client import chat_completion
from restaurant_rec.phases.phase3.models import LlmRecommendationResponse
from restaurant_rec.phases.phase3.parse import extract_json_object

SYSTEM_RANK = """You are an expert restaurant recommender for India. You must only recommend restaurants whose id appears in the provided JSON list. Do not invent venues or ids.
Respond with a single JSON object only (no markdown), with this exact shape:
{"summary": "one short sentence", "recommendations": [{"restaurant_id": "<id from input>", "rank": 1, "explanation": "one sentence citing rating and cost from the data"}]}
Use consecutive ranks starting at 1. Include at most the top {top_k} picks."""


def shortlist_rows_for_prompt(df: pd.DataFrame) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for _, r in df.iterrows():
        rows.append(
            {
                "id": r["id"],
                "name": r["name"],
                "cuisines": r["cuisines"],
                "rating": float(r["rating"]) if pd.notna(r["rating"]) else None,
                "cost_for_two": float(r["cost_for_two"]) if pd.notna(r["cost_for_two"]) else None,
                "locality": r.get("locality"),
            }
        )
    return rows


def rank_shortlist_with_groq(
    shortlist: pd.DataFrame,
    prefs: UserPreferences,
    *,
    llm: LlmConfig | None = None,
) -> LlmRecommendationResponse:
    cfg = llm or LlmConfig()
    top_k = min(cfg.display_top_k, len(shortlist), 5)
    restaurants = shortlist_rows_for_prompt(shortlist)
    payload = {
        "user_preferences": {
            "location": prefs.location,
            "budget_max_inr": prefs.budget_max_inr,
            "cuisine": prefs.cuisine,
            "min_rating": prefs.min_rating,
            "extras": prefs.extras,
        },
        "restaurants": restaurants,
    }
    user_msg = json.dumps(payload, ensure_ascii=False)
    messages = [
        {"role": "system", "content": SYSTEM_RANK.format(top_k=top_k)},
        {
            "role": "user",
            "content": user_msg
            + "\n\nReturn JSON only. restaurant_id must match an id from restaurants[].id .",
        },
    ]
    raw = chat_completion(messages, llm=cfg, max_tokens=min(cfg.max_tokens, 1500))
    data = extract_json_object(raw)
    return LlmRecommendationResponse.model_validate(data)
