from __future__ import annotations

from restaurant_rec.phases.phase1.schema import RestaurantRecord
from restaurant_rec.phases.phase1.transform import collapse_spaces


def validation_error_code(rec: RestaurantRecord) -> str | None:
    """
    Return a machine-readable drop reason, or None if the row is kept.

    Policy: require non-empty name; rating must be in [0, 5] when present;
    require at least one of city or locality for location-style filtering.
    """
    if not rec.name or not collapse_spaces(rec.name):
        return "missing_name"
    if rec.rating is not None and not (0 <= rec.rating <= 5):
        return "invalid_rating"
    if not (rec.city or rec.locality):
        return "missing_location"
    return None
