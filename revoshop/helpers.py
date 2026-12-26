"""Small helpers shared by the routes."""
from flask import abort, current_app, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from revoshop.errors import error_response
from revoshop.extensions import db


def read_json():
    """Return the JSON object in the request body, or stop with 400."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        abort(400, description="Request body must be a non-empty JSON object")
    return data


def commit_or_error(conflict_message):
    """Commit the session. Return None on success, or an error response.

    IntegrityError comes first because it is a kind of SQLAlchemyError. Every
    failure rolls back, so the session stays usable.
    """
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error_response(conflict_message, 409)
    except SQLAlchemyError as error:
        db.session.rollback()
        current_app.logger.error("Commit failed", exc_info=error)
        return error_response("A database error occurred. Please try again.", 500)
    return None
