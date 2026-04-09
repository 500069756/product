"""
Live Groq API checks (3 tests). Skips if no key in environment / .env / .evn.

Run only these:
  pytest tests/test_groq_integration.py -v
"""

from __future__ import annotations

import pandas as pd
import pytest

from restaurant_rec.config import FilterConfig, LlmConfig, load_config
from restaurant_rec.phases.phase2 import UserPreferences, filter_restaurants
from restaurant_rec.phases.phase3 import chat_completion, groq_api_key, rank_shortlist_with_groq
from restaurant_rec.phases.phase3.env_load import load_project_dotenv


@pytest.fixture(scope="module", autouse=True)
def _load_env():
    load_project_dotenv()


def _require_groq_key():
    if not groq_api_key():
        pytest.skip("Set GROQ_API_KEY or XAI_API_KEY in .env or .evn at project root.")


@pytest.mark.groq
def test_groq_connection_returns_content():
    _require_groq_key()
    out = chat_completion(
        [
            {"role": "system", "content": "You are a ping service."},
            {"role": "user", "content": 'Reply with exactly the word OK and nothing else.'},
        ],
        llm=LlmConfig(model="llama-3.3-70b-versatile", temperature=0, max_tokens=8),
        max_tokens=8,
    )
    assert out, "Empty completion from Groq"
    assert "ok" in out.lower(), f"Unexpected reply: {out!r}"


@pytest.mark.groq
def test_groq_restaurant_json_ranking_small_shortlist():
    _require_groq_key()
    df = pd.DataFrame(
        [
            {
                "id": "t1",
                "name": "Spice Hub",
                "city": "Bangalore",
                "locality": "Koramangala",
                "cuisines": ["North Indian"],
                "rating": 4.3,
                "cost_for_two": 900.0,
                "votes": 50,
            },
            {
                "id": "t2",
                "name": "Pasta Point",
                "city": "Bangalore",
                "locality": "Koramangala",
                "cuisines": ["Italian"],
                "rating": 4.1,
                "cost_for_two": 1400.0,
                "votes": 30,
            },
            {
                "id": "t3",
                "name": "Budget Bites",
                "city": "Bangalore",
                "locality": "Koramangala",
                "cuisines": ["Fast Food"],
                "rating": 3.9,
                "cost_for_two": 400.0,
                "votes": 120,
            },
        ]
    )
    prefs = UserPreferences(
        location="Koramangala",
        budget_max_inr=1200,
        cuisine="Indian",
        min_rating=3.5,
        extras="quick lunch",
    )
    llm = LlmConfig(model="llama-3.3-70b-versatile", temperature=0.2, max_tokens=1024, display_top_k=3)
    result = rank_shortlist_with_groq(df, prefs, llm=llm)
    assert result.summary.strip(), "Expected non-empty summary"
    assert result.recommendations, "Expected at least one recommendation"
    allowed = {row["id"] for _, row in df.iterrows()}
    for item in result.recommendations:
        assert item.restaurant_id in allowed, f"Unknown id {item.restaurant_id!r}"
        assert item.explanation.strip()
    ranks = [r.rank for r in result.recommendations]
    assert ranks == sorted(ranks), "Ranks should be ordered"


@pytest.mark.groq
def test_groq_end_to_end_filter_then_rank():
    _require_groq_key()
    catalog = pd.DataFrame(
        [
            {
                "id": "a",
                "name": "R1",
                "city": "Bangalore",
                "locality": "Indiranagar",
                "cuisines": ["Chinese", "Thai"],
                "rating": 4.4,
                "cost_for_two": 800.0,
                "votes": 90,
            },
            {
                "id": "b",
                "name": "R2",
                "city": "Bangalore",
                "locality": "Indiranagar",
                "cuisines": ["Chinese"],
                "rating": 4.0,
                "cost_for_two": 600.0,
                "votes": 40,
            },
            {
                "id": "c",
                "name": "R3",
                "city": "Bangalore",
                "locality": "HSR",
                "cuisines": ["Chinese"],
                "rating": 4.8,
                "cost_for_two": 500.0,
                "votes": 200,
            },
        ]
    )
    prefs = UserPreferences(
        location="Indiranagar",
        budget_max_inr=1000,
        cuisine="Chinese",
        min_rating=3.5,
    )
    fr = filter_restaurants(catalog, prefs, FilterConfig(max_shortlist_candidates=10))
    assert fr.empty_reason is None and len(fr.shortlist) >= 2
    llm_cfg = load_config().llm
    result = rank_shortlist_with_groq(fr.shortlist, prefs, llm=llm_cfg)
    assert result.recommendations, "LLM should rank filtered Indiranagar rows"
    top_ids = {item.restaurant_id for item in result.recommendations}
    assert top_ids <= {"a", "b"}, "Must only recommend ids from the shortlist (Indiranagar)"
