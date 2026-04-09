from __future__ import annotations

import pandas as pd
import pytest

from restaurant_rec.config import FilterConfig
from restaurant_rec.phases.phase2 import (
    EmptyReason,
    UserPreferences,
    filter_restaurants,
    load_catalog,
)


def _catalog() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "id": "1",
                "name": "A",
                "city": "Bangalore",
                "locality": "Banashankari",
                "cuisines": ["North Indian", "Chinese"],
                "rating": 4.2,
                "cost_for_two": 800.0,
                "votes": 100,
            },
            {
                "id": "2",
                "name": "B",
                "city": "Bangalore",
                "locality": "Koramangala",
                "cuisines": ["Italian", "Pizza"],
                "rating": 4.5,
                "cost_for_two": 1500.0,
                "votes": 200,
            },
            {
                "id": "3",
                "name": "C",
                "city": "Mumbai",
                "locality": "Bandra",
                "cuisines": ["Chinese"],
                "rating": 3.8,
                "cost_for_two": 600.0,
                "votes": 50,
            },
            {
                "id": "4",
                "name": "D",
                "city": "Bangalore",
                "locality": "Indiranagar",
                "cuisines": ["Cafe"],
                "rating": 4.9,
                "cost_for_two": None,
                "votes": 10,
            },
        ]
    )


def test_preferences_cuisine_string():
    p = UserPreferences(
        location="Bangalore",
        budget_max_inr=2000,
        cuisine="Italian, Pizza",
        min_rating=4.0,
    )
    assert "Italian" in p.cuisine
    assert "Pizza" in p.cuisine


def test_preferences_cuisine_list():
    p = UserPreferences(
        location="X",
        budget_max_inr=1000,
        cuisine=["Italian"],
        min_rating=3.0,
    )
    assert p.cuisine == ["Italian"]


def test_no_location_match():
    r = filter_restaurants(
        _catalog(),
        UserPreferences(
            location="Delhi",
            budget_max_inr=5000,
            cuisine="Chinese",
            min_rating=3.0,
        ),
    )
    assert r.empty_reason == EmptyReason.NO_LOCATION_MATCH
    assert r.shortlist_size == 0


def test_no_cuisine_match():
    r = filter_restaurants(
        _catalog(),
        UserPreferences(
            location="Bangalore",
            budget_max_inr=5000,
            cuisine="Mexican",
            min_rating=3.0,
        ),
    )
    assert r.empty_reason == EmptyReason.NO_CUISINE_MATCH


def test_no_rating_match():
    r = filter_restaurants(
        _catalog(),
        UserPreferences(
            location="Mumbai",
            budget_max_inr=5000,
            cuisine="Chinese",
            min_rating=4.5,
        ),
    )
    assert r.empty_reason == EmptyReason.NO_RATING_MATCH


def test_no_budget_match():
    r = filter_restaurants(
        _catalog(),
        UserPreferences(
            location="Bangalore",
            budget_max_inr=500,
            cuisine="Indian",
            min_rating=3.0,
        ),
    )
    assert r.empty_reason == EmptyReason.NO_BUDGET_MATCH


def test_strict_budget_excludes_unknown_cost():
    """Rows with null cost_for_two must not pass the budget filter."""
    r = filter_restaurants(
        _catalog(),
        UserPreferences(
            location="Indiranagar",
            budget_max_inr=10000,
            cuisine="Cafe",
            min_rating=4.0,
        ),
    )
    assert r.empty_reason == EmptyReason.NO_BUDGET_MATCH


def test_success_sort_and_cap():
    cfg = FilterConfig(max_shortlist_candidates=1)
    r = filter_restaurants(
        _catalog(),
        UserPreferences(
            location="Bangalore",
            budget_max_inr=5000,
            cuisine="Indian",
            min_rating=3.5,
        ),
        filter_config=cfg,
    )
    assert r.empty_reason is None
    assert len(r.shortlist) == 1
    # Higher rating wins among Bangalore North Indian / matches
    assert r.shortlist.iloc[0]["id"] in ("1", "2")


def test_locality_match():
    r = filter_restaurants(
        _catalog(),
        UserPreferences(
            location="Koramangala",
            budget_max_inr=5000,
            cuisine="Italian",
            min_rating=4.0,
        ),
    )
    assert r.empty_reason is None
    assert len(r.shortlist) == 1
    assert r.shortlist.iloc[0]["id"] == "2"


def test_min_rating_relax():
    cfg = FilterConfig(
        max_shortlist_candidates=10,
        min_rating_relax_enabled=True,
        min_rating_relax_delta=0.5,
    )
    r = filter_restaurants(
        _catalog(),
        UserPreferences(
            location="Mumbai",
            budget_max_inr=5000,
            cuisine="Chinese",
            min_rating=4.2,
        ),
        filter_config=cfg,
    )
    assert r.empty_reason is None
    assert r.relax_applied is True
    assert r.shortlist.iloc[0]["id"] == "3"


def test_load_catalog_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_catalog(tmp_path / "nope.parquet")


def test_load_catalog_bad_columns(tmp_path):
    p = tmp_path / "x.parquet"
    pd.DataFrame({"a": [1]}).to_parquet(p)
    with pytest.raises(ValueError, match="missing required columns"):
        load_catalog(p)
