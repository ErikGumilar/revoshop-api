"""Input checks shared by the routes.

A validator returns (None, None) when the data is valid, or (message, status):
400 when a field is missing or has the wrong type, 422 when its type is right
but its value breaks a rule.
"""
import re
from decimal import Decimal

MAX_INTEGER = 2_147_483_647  # PostgreSQL INTEGER
MAX_PRICE = Decimal("9999999999.99")  # NUMERIC(12, 2)
EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def check_text(data, field, maximum, minimum=1):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        return f"{field} is required and must be a non-empty string", 400
    if not minimum <= len(value.strip()) <= maximum:
        return f"{field} must be {minimum} to {maximum} characters long", 422
    return None, None


def check_optional_text(data, field):
    if data.get(field) is not None and not isinstance(data[field], str):
        return f"{field} must be a string", 400
    return None, None


def check_integer(value, field, minimum):
    # bool is a subclass of int in Python, so true would pass as 1.
    if isinstance(value, bool) or not isinstance(value, int):
        return f"{field} is required and must be an integer", 400
    if not minimum <= value <= MAX_INTEGER:
        return f"{field} must be between {minimum} and {MAX_INTEGER}", 422
    return None, None


def check_price(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return "price is required and must be a number", 400
    amount = Decimal(str(value))
    if not amount.is_finite():
        return "price must be a finite number", 400
    if amount < 0:
        return "price cannot be negative", 422
    if amount > MAX_PRICE or amount != round(amount, 2):
        return f"price must be at most {MAX_PRICE} with no more than 2 decimal places", 422
    return None, None


def first_problem(checks):
    """Run the checks in order and return the first failure."""
    for check in checks:
        message, status = check()
        if message:
            return message, status
    return None, None


def validate_registration(data):
    for field, minimum, maximum in (("username", 3, 50), ("email", 5, 255), ("password", 8, 128)):
        message, status = check_text(data, field, maximum, minimum)
        if message:
            return message, status
    if not EMAIL_PATTERN.fullmatch(data["email"].strip()):
        return "email is not a valid email address", 422
    return None, None


def validate_login(data):
    for field in ("email", "password"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            return f"{field} is required and must be a non-empty string", 400
    return None, None


PRODUCT_FIELDS = ("name", "price", "category_id", "stock", "description")


def validate_product(data, partial=False):
    """partial=True is for PUT: only the fields that were sent are checked."""
    if partial and not any(field in data for field in PRODUCT_FIELDS):
        return f"Send at least one of: {', '.join(PRODUCT_FIELDS)}", 400

    checks = {
        "name": lambda: check_text(data, "name", 150),
        "price": lambda: check_price(data.get("price")),
        "category_id": lambda: check_integer(data.get("category_id"), "category_id", 1),
        "stock": lambda: check_integer(data.get("stock"), "stock", 0),
        "description": lambda: check_optional_text(data, "description"),
    }
    required = () if partial else ("name", "price", "category_id")
    return first_problem(
        check for field, check in checks.items() if field in data or field in required
    )


CATEGORY_FIELDS = ("name", "description")


def validate_category(data, partial=False):
    if partial and not any(field in data for field in CATEGORY_FIELDS):
        return f"Send at least one of: {', '.join(CATEGORY_FIELDS)}", 400
    checks = [lambda: check_optional_text(data, "description")]
    if "name" in data or not partial:
        checks.insert(0, lambda: check_text(data, "name", 100))
    return first_problem(checks)
