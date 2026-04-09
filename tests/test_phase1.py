from __future__ import annotations

import pandas as pd

from restaurant_rec.phases.phase1.columns import (
    COL_ADDRESS,
    COL_APPROX_COST,
    COL_CUISINES,
    COL_DISH_LIKED,
    COL_LISTED_CITY,
    COL_LOCATION,
    COL_NAME,
    COL_RATE,
    COL_REST_TYPE,
    COL_VOTES,
)
from restaurant_rec.phases.phase1.mapping import raw_row_to_record
from restaurant_rec.phases.phase1.transform import (
    disambiguate_duplicate_ids,
    parse_cost_inr,
    parse_cuisine_list,
    parse_rating,
    stable_restaurant_id,
)
from restaurant_rec.phases.phase1.validate import validation_error_code


def _sample_row(**overrides):
    base = {
        COL_NAME: "Jalsa",
        COL_ADDRESS: "942, 21st Main Road, Banashankari, Bangalore",
        COL_LOCATION: "Banashankari",
        COL_LISTED_CITY: "Banashankari",
        COL_CUISINES: "North Indian, Mughlai, Chinese",
        COL_RATE: "4.1/5",
        COL_VOTES: 775,
        COL_APPROX_COST: "800",
        COL_REST_TYPE: "Casual Dining",
        COL_DISH_LIKED: "Pasta, Biryani",
    }
    base.update(overrides)
    return base


def test_parse_rating():
    assert parse_rating("4.1/5") == 4.1
    assert parse_rating("NEW") is None
    assert parse_rating("-") is None


def test_parse_cost():
    assert parse_cost_inr("800") == 800.0
    assert parse_cost_inr("1,200") == 1200.0
    assert parse_cost_inr("₹2,500") == 2500.0


def test_parse_cuisines():
    assert parse_cuisine_list("A, B | C") == ["A", "B", "C"]


def test_city_from_address():
    rec = raw_row_to_record(_sample_row())
    assert rec.city == "Bangalore"
    assert rec.locality == "Banashankari"
    assert rec.rating == 4.1
    assert rec.cost_for_two == 800.0
    assert rec.votes == 775
    assert "North Indian" in rec.cuisines
    assert validation_error_code(rec) is None


def test_drop_missing_name():
    rec = raw_row_to_record(_sample_row(**{COL_NAME: "  "}))
    assert validation_error_code(rec) == "missing_name"


def test_stable_id_deterministic():
    a = stable_restaurant_id("Jalsa", "Banashankari", "Bangalore")
    b = stable_restaurant_id("Jalsa", "Banashankari", "Bangalore")
    assert a == b
    assert len(a) == 16


def test_disambiguate_ids():
    from restaurant_rec.phases.phase1.schema import RestaurantRecord

    r1 = RestaurantRecord(id="abc", name="A", city="X", locality="Y", cuisines=[], rating=4.0)
    r2 = RestaurantRecord(id="abc", name="B", city="X", locality="Y", cuisines=[], rating=4.0)
    out = disambiguate_duplicate_ids([r1, r2])
    assert out[0].id == "abc"
    assert out[1].id == "abc_2"


def test_parquet_roundtrip_columns():
    from restaurant_rec.phases.phase1.schema import RestaurantRecord

    rec = raw_row_to_record(_sample_row())
    df = pd.DataFrame([rec.model_dump_parquet_row()])
    assert "cuisines" in df.columns
    assert isinstance(df.iloc[0]["cuisines"], list)
