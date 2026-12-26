"""Small helpers shared by the routes."""
from flask import abort, request


def read_json():
    """Return the JSON object in the request body, or stop with 400."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        abort(400, description="Request body must be a non-empty JSON object")
    return data
