from __future__ import annotations

import hashlib
import re

# Normalized metro / city tokens we try to recover from trailing address segments
_METRO_ALIASES: dict[str, str] = {
    "bengaluru": "Bangalore",
    "bangalore": "Bangalore",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "gurgaon": "Gurgaon",
    "gurugram": "Gurgaon",
    "noida": "Noida",
    "greater noida": "Noida",
    "chennai": "Chennai",
    "madras": "Chennai",
    "hyderabad": "Hyderabad",
    "secunderabad": "Hyderabad",
    "pune": "Pune",
    "kolkata": "Kolkata",
    "calcutta": "Kolkata",
    "ahmedabad": "Ahmedabad",
    "jaipur": "Jaipur",
    "indore": "Indore",
    "chandigarh": "Chandigarh",
    "lucknow": "Lucknow",
    "kochi": "Kochi",
    "cochin": "Kochi",
    "goa": "Goa",
}


def collapse_spaces(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())


def normalize_city(s: str | None) -> str | None:
    if s is None:
        return None
    t = collapse_spaces(s)
    if not t:
        return None
    key = t.lower()
    if key in _METRO_ALIASES:
        return _METRO_ALIASES[key]
    return t.title()


def normalize_locality(s: str | None) -> str | None:
    if s is None:
        return None
    t = collapse_spaces(s)
    return t if t else None


def extract_city_from_address(address: str | None) -> str | None:
    """Use the trailing segment of a comma-separated Indian address when it is a known metro."""
    if not address:
        return None
    parts = [collapse_spaces(p) for p in address.split(",") if collapse_spaces(p)]
    if not parts:
        return None
    last = parts[-1].lower()
    return _METRO_ALIASES.get(last)


def resolve_city(listed_city: str | None, address: str | None) -> str | None:
    """
    Prefer metro inferred from address tail; fall back to listed_in(city).
    The HF `listed_in(city)` field is often a zone name (e.g. Banashankari), not the metro.
    """
    from_addr = extract_city_from_address(address)
    if from_addr:
        return from_addr
    lc = normalize_city(listed_city)
    return lc


def parse_cuisine_list(raw: str | None) -> list[str]:
    if not raw:
        return []
    parts = re.split(r"[,|/]", raw)
    out: list[str] = []
    seen: set[str] = set()
    for p in parts:
        c = collapse_spaces(p)
        if not c:
            continue
        key = c.casefold()
        if key not in seen:
            seen.add(key)
            out.append(c)
    return out


_rate_re = re.compile(r"^(\d+(?:\.\d+)?)\s*/\s*5\s*$")
_rate_plain = re.compile(r"^(\d+(?:\.\d+)?)\s*$")


def parse_rating(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = collapse_spaces(str(raw))
    if not s or s in {"-", "NEW", "nan", "None"}:
        return None
    m = _rate_re.match(s)
    if m:
        return float(m.group(1))
    m = _rate_plain.match(s)
    if m:
        val = float(m.group(1))
        return val if 0 <= val <= 5 else None
    return None


_cost_re = re.compile(r"[\d,]+")


def parse_cost_inr(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = collapse_spaces(str(raw)).replace("₹", "").replace("Rs.", "").replace("RS.", "")
    m = _cost_re.search(s)
    if not m:
        return None
    digits = m.group(0).replace(",", "")
    try:
        return float(digits)
    except ValueError:
        return None


def parse_votes(raw: object) -> int | None:
    if raw is None:
        return None
    try:
        v = int(raw)
        return v if v >= 0 else None
    except (TypeError, ValueError):
        return None


def stable_restaurant_id(name: str, locality: str | None, city: str | None) -> str:
    key = "|".join(
        [
            collapse_spaces(name).casefold(),
            (locality or "").casefold(),
            (city or "").casefold(),
        ]
    )
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def build_raw_features(rest_type: str | None, dish_liked: str | None, max_len: int = 500) -> str | None:
    parts: list[str] = []
    if rest_type and collapse_spaces(rest_type):
        parts.append(f"type: {collapse_spaces(rest_type)}")
    if dish_liked and collapse_spaces(dish_liked):
        dl = collapse_spaces(dish_liked)
        if len(dl) > max_len:
            dl = dl[: max_len - 3] + "..."
        parts.append(f"dishes: {dl}")
    if not parts:
        return None
    return " | ".join(parts)


def disambiguate_duplicate_ids(records: list) -> list:
    """Return new list with unique ids (suffix _2, _3, … on collision)."""
    from restaurant_rec.phases.phase1.schema import RestaurantRecord

    occupied: set[str] = set()
    out: list[RestaurantRecord] = []
    for rec in records:
        rid = rec.id
        if rid not in occupied:
            occupied.add(rid)
            out.append(rec)
            continue
        n = 2
        while f"{rid}_{n}" in occupied:
            n += 1
        new_id = f"{rid}_{n}"
        occupied.add(new_id)
        out.append(rec.model_copy(update={"id": new_id}))
    return out
