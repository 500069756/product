from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

import pandas as pd

from restaurant_rec.config import FilterConfig
from restaurant_rec.phases.phase1.transform import (
    collapse_spaces,
    normalize_city,
    normalize_locality,
    parse_cuisine_list,
)
from restaurant_rec.phases.phase2.preferences import UserPreferences


class EmptyReason(StrEnum):
    NO_LOCATION_MATCH = "NO_LOCATION_MATCH"
    NO_LOCALITY_MATCH = "NO_LOCALITY_MATCH"
    NO_CUISINE_MATCH = "NO_CUISINE_MATCH"
    NO_RATING_MATCH = "NO_RATING_MATCH"
    NO_BUDGET_MATCH = "NO_BUDGET_MATCH"
    NO_MATCHES = "NO_MATCHES"


@dataclass(frozen=True)
class FilterResult:
    """Deterministic filter output for Phase 3."""

    shortlist: pd.DataFrame
    empty_reason: EmptyReason | None
    relax_applied: bool = False

    @property
    def shortlist_size(self) -> int:
        return len(self.shortlist)


def _user_locality_keys(user_locality: str) -> set[str]:
    """Casefolded keys to match against normalized catalog locality."""
    s = collapse_spaces(user_locality)
    keys: set[str] = {s.casefold()}
    nl = normalize_locality(s)
    if nl:
        keys.add(nl.casefold())
    return {k for k in keys if k}


def _row_locality_keys(row: pd.Series) -> set[str]:
    keys: set[str] = set()
    loc = row.get("locality")
    if loc is not None and not (isinstance(loc, float) and pd.isna(loc)) and str(loc).strip():
        nl = normalize_locality(str(loc))
        if nl:
            keys.add(nl.casefold())
    return keys


def _matches_locality(row: pd.Series, user_keys: set[str]) -> bool:
    return bool(user_keys & _row_locality_keys(row))


def _cell_cuisines(cell: object) -> list[str]:
    if cell is None or (isinstance(cell, float) and pd.isna(cell)):
        return []
    if isinstance(cell, list):
        return [str(c) for c in cell if c is not None and str(c).strip()]
    return parse_cuisine_list(str(cell))


def _matches_cuisine(row: pd.Series, user_tokens: list[str]) -> bool:
    row_cuisines = _cell_cuisines(row.get("cuisines"))
    if not row_cuisines or not user_tokens:
        return False
    row_lower = [c.casefold() for c in row_cuisines]
    for ut in user_tokens:
        u = ut.casefold()
        for rc in row_lower:
            if u == rc or u in rc or rc in u:
                return True
    return False


def _rating_mask(series: pd.Series, min_rating: float) -> pd.Series:
    return series.notna() & (series >= min_rating)


def _budget_mask(cost: pd.Series, budget_max: float) -> pd.Series:
    # Strict: require known cost_for_two and cost <= budget (Phase 2 policy).
    return cost.notna() & (cost <= budget_max)


def filter_restaurants(
    catalog_df: pd.DataFrame,
    prefs: UserPreferences,
    filter_config: FilterConfig | None = None,
) -> FilterResult:
    """
    Apply location (city) → locality → cuisine → rating → budget, then sort by rating and votes.
    Returns top 10 restaurants for the LLM to rank.
    """
    cfg = filter_config or FilterConfig()
    # Fixed: return top 10 restaurants for LLM ranking
    max_n = 10

    # 1. Filter by City (Location)
    if "city" in catalog_df.columns:
        city_mask = catalog_df["city"].str.casefold() == prefs.location.casefold()
        after_location = catalog_df.loc[city_mask]
    else:
        after_location = catalog_df

    if after_location.empty:
        return FilterResult(
            shortlist=after_location,
            empty_reason=EmptyReason.NO_LOCATION_MATCH,
        )

    # 2. Filter by Locality
    user_loc_keys = _user_locality_keys(prefs.locality)
    loc_mask = after_location.apply(lambda r: _matches_locality(r, user_loc_keys), axis=1)
    after_loc = after_location.loc[loc_mask]
    
    if after_loc.empty:
        return FilterResult(
            shortlist=after_loc,
            empty_reason=EmptyReason.NO_LOCALITY_MATCH,
        )

    cuisine_mask = after_loc.apply(lambda r: _matches_cuisine(r, prefs.cuisine), axis=1)
    after_cuisine = after_loc.loc[cuisine_mask]
    if after_cuisine.empty:
        return FilterResult(
            shortlist=after_cuisine,
            empty_reason=EmptyReason.NO_CUISINE_MATCH,
        )

    rating_mask = _rating_mask(after_cuisine["rating"], prefs.min_rating)
    after_rating = after_cuisine.loc[rating_mask]
    relax_applied = False

    if after_rating.empty and cfg.min_rating_relax_enabled:
        relaxed = max(0.0, prefs.min_rating - cfg.min_rating_relax_delta)
        rating_mask = _rating_mask(after_cuisine["rating"], relaxed)
        after_rating = after_cuisine.loc[rating_mask]
        relax_applied = True

    if after_rating.empty:
        return FilterResult(
            shortlist=after_rating,
            empty_reason=EmptyReason.NO_RATING_MATCH,
            relax_applied=relax_applied,
        )

    budget_mask = _budget_mask(after_rating["cost_for_two"], prefs.budget_max_inr)
    after_budget = after_rating.loc[budget_mask]
    if after_budget.empty:
        return FilterResult(
            shortlist=after_budget,
            empty_reason=EmptyReason.NO_BUDGET_MATCH,
            relax_applied=relax_applied,
        )

    votes_col = after_budget["votes"].fillna(0)
    tmp = after_budget.assign(_votes_sort=votes_col)
    sorted_df = tmp.sort_values(
        by=["rating", "_votes_sort"],
        ascending=[False, False],
        na_position="last",
    ).drop(columns=["_votes_sort"])

    shortlist = sorted_df.head(max_n).reset_index(drop=True)
    return FilterResult(
        shortlist=shortlist,
        empty_reason=None,
        relax_applied=relax_applied,
    )


def get_fixed_shortlist_size() -> int:
    """Return the fixed number of restaurants to send to the LLM."""
    return 10
