"""Input checks shared by the routes.

A validator returns (None, None) when the data is valid, or (message, status):
400 when a field is missing or has the wrong type, 422 when its type is right
but its value breaks a rule.
"""
import re

EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def check_text(data, field, maximum, minimum=1):
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        return f"{field} is required and must be a non-empty string", 400
    if not minimum <= len(value.strip()) <= maximum:
        return f"{field} must be {minimum} to {maximum} characters long", 422
    return None, None


def validate_registration(data):
    for field, minimum, maximum in (("username", 3, 50), ("email", 5, 255), ("password", 8, 128)):
        message, status = check_text(data, field, maximum, minimum)
        if message:
            return message, status
    if not EMAIL_PATTERN.fullmatch(data["email"].strip()):
        return "email is not a valid email address", 422
    return None, None
