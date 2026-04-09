"""Hugging Face dataset `ManikaSaini/zomato-restaurant-recommendation` column names."""

# Verified against datasets.load_dataset(...).column_names
COL_URL = "url"
COL_ADDRESS = "address"
COL_NAME = "name"
COL_ONLINE_ORDER = "online_order"
COL_BOOK_TABLE = "book_table"
COL_RATE = "rate"
COL_VOTES = "votes"
COL_PHONE = "phone"
COL_LOCATION = "location"  # locality / area
COL_REST_TYPE = "rest_type"
COL_DISH_LIKED = "dish_liked"
COL_CUISINES = "cuisines"
COL_APPROX_COST = "approx_cost(for two people)"
COL_REVIEWS_LIST = "reviews_list"
COL_MENU_ITEM = "menu_item"
COL_LISTED_TYPE = "listed_in(type)"
COL_LISTED_CITY = "listed_in(city)"

REQUIRED_RAW_COLUMNS = (
    COL_NAME,
    COL_LOCATION,
    COL_LISTED_CITY,
    COL_CUISINES,
    COL_RATE,
    COL_VOTES,
    COL_APPROX_COST,
    COL_ADDRESS,
)
