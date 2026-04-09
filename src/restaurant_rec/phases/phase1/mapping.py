from __future__ import annotations

from typing import Any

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
from restaurant_rec.phases.phase1.schema import RestaurantRecord
from restaurant_rec.phases.phase1.transform import (
    build_raw_features,
    collapse_spaces,
    normalize_locality,
    parse_cost_inr,
    parse_cuisine_list,
    parse_rating,
    parse_votes,
    resolve_city,
    stable_restaurant_id,
)


def raw_row_to_record(raw: dict[str, Any]) -> RestaurantRecord:
    """Map one HF row dict to canonical `RestaurantRecord` (pre-validation)."""
    name = collapse_spaces(str(raw.get(COL_NAME) or ""))
    locality = normalize_locality(
        None if raw.get(COL_LOCATION) is None else str(raw.get(COL_LOCATION))
    )
    listed_city = None if raw.get(COL_LISTED_CITY) is None else str(raw.get(COL_LISTED_CITY))
    address = None if raw.get(COL_ADDRESS) is None else str(raw.get(COL_ADDRESS))
    city = resolve_city(listed_city, address)

    cuisines = parse_cuisine_list(
        None if raw.get(COL_CUISINES) is None else str(raw.get(COL_CUISINES))
    )
    rating = parse_rating(None if raw.get(COL_RATE) is None else str(raw.get(COL_RATE)))
    cost = parse_cost_inr(
        None if raw.get(COL_APPROX_COST) is None else str(raw.get(COL_APPROX_COST))
    )
    votes = parse_votes(raw.get(COL_VOTES))

    rest_type = None if raw.get(COL_REST_TYPE) is None else str(raw.get(COL_REST_TYPE))
    dish_liked = None if raw.get(COL_DISH_LIKED) is None else str(raw.get(COL_DISH_LIKED))
    raw_features = build_raw_features(rest_type, dish_liked)

    rid = stable_restaurant_id(name, locality, city)

    return RestaurantRecord(
        id=rid,
        name=name,
        city=city,
        locality=locality,
        cuisines=cuisines,
        rating=rating,
        cost_for_two=cost,
        votes=votes,
        address=address,
        raw_features=raw_features,
    )
