from __future__ import annotations

import logging
from typing import Any

import pandas as pd
from fastapi import APIRouter, Depends

from restaurant_rec.config import AppConfig
from restaurant_rec.phases.phase2.filter import EmptyReason, filter_restaurants
from restaurant_rec.phases.phase2.preferences import UserPreferences
from restaurant_rec.phases.phase3.rank import rank_shortlist_with_groq
from restaurant_rec.phases.phase4.deps import get_catalog, get_config
from restaurant_rec.phases.phase4.models import RecommendItem, RecommendMeta, RecommendResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["Recommend"])

EMPTY_MESSAGE_MAP = {
    EmptyReason.NO_LOCALITY_MATCH: "We couldn't find any restaurants in that location.",
    EmptyReason.NO_CUISINE_MATCH: "We couldn't find any restaurants serving that cuisine in your location.",
    EmptyReason.NO_RATING_MATCH: "No restaurants met your minimum rating requirement.",
    EmptyReason.NO_BUDGET_MATCH: "No restaurants met your budget requirement.",
    EmptyReason.NO_MATCHES: "We couldn't find any restaurants matching your preferences.",
}


@router.post("/recommend", response_model=RecommendResponse)
def recommend(
    prefs: UserPreferences,
    config: AppConfig = Depends(get_config),
    catalog: pd.DataFrame = Depends(get_catalog),
) -> Any:
    # Phase 2: Filter
    filter_result = filter_restaurants(catalog, prefs, config.filter)
    
    meta = RecommendMeta(
        prompt_version=config.llm.prompt_version,
        relax_applied=filter_result.relax_applied,
    )
    
    if filter_result.shortlist.empty:
        reason_val = filter_result.empty_reason.value if filter_result.empty_reason else None
        meta.empty_reason = reason_val
        summary = EMPTY_MESSAGE_MAP.get(filter_result.empty_reason, "No restaurants found.") if filter_result.empty_reason else "No restaurants found."
        return RecommendResponse(items=[], summary=summary, meta=meta)
    
    # Phase 3: Rank with Groq
    try:
        llm_response = rank_shortlist_with_groq(filter_result.shortlist, prefs, llm=config.llm)
    except Exception:
        logger.exception("LLM recommendation failed")
        # Fallback if Phase 3 calls fail: return sorted shortlist directly
        meta.degraded = True
        return fallback_recommendation(filter_result.shortlist, config.llm.display_top_k, meta)
        
    # Merge Phase 3 output with catalog
    catalog_by_id = filter_result.shortlist.set_index("id").to_dict(orient="index")
    items: list[RecommendItem] = []
    
    for rec in llm_response.recommendations:
        row = catalog_by_id.get(rec.restaurant_id)
        if not row:
            logger.warning("LLM hallucinated restaurant id: %s", rec.restaurant_id)
            continue
            
        # Optional: handle if cuisines is a list or scalar
        c_val = row.get("cuisines")
        if isinstance(c_val, str):
            c_list = [c_val]
        elif isinstance(c_val, list):
            c_list = c_val
        else:
            c_list = []

        items.append(
            RecommendItem(
                id=rec.restaurant_id,
                name=row.get("name"),
                cuisines=c_list,
                rating=float(row.get("rating")) if pd.notna(row.get("rating")) else None,
                cost_for_two=float(row.get("cost_for_two")) if pd.notna(row.get("cost_for_two")) else None,
                locality=row.get("locality"),
                explanation=rec.explanation,
                rank=rec.rank,
            )
        )
        
    items.sort(key=lambda x: x.rank or 999)
    summary = llm_response.summary or f"Found {len(items)} top recommendations for you."
    
    return RecommendResponse(items=items, summary=summary, meta=meta)


def fallback_recommendation(shortlist: pd.DataFrame, top_k: int, meta: RecommendMeta) -> RecommendResponse:
    items: list[RecommendItem] = []
    # Assumes shortlist is already sorted by rating
    for i, (_, row) in enumerate(shortlist.head(top_k).iterrows(), start=1):
        c_val = row.get("cuisines")
        if isinstance(c_val, str):
            c_list = [c_val]
        elif isinstance(c_val, list):
            c_list = c_val
        else:
            c_list = []

        items.append(
            RecommendItem(
                id=row["id"],
                name=row.get("name"),
                cuisines=c_list,
                rating=float(row.get("rating")) if pd.notna(row.get("rating")) else None,
                cost_for_two=float(row.get("cost_for_two")) if pd.notna(row.get("cost_for_two")) else None,
                locality=row.get("locality"),
                explanation="Recommended based on rating and popularity (fallback).",
                rank=i,
            )
        )
    return RecommendResponse(
        items=items,
        summary=f"Found {len(items)} recommendations based on your preferences.",
        meta=meta,
    )
