"""Error responses: always JSON, always shaped {"error": "message"}."""
from flask import jsonify
from sqlalchemy.exc import DataError, IntegrityError, OperationalError, SQLAlchemyError
from werkzeug.exceptions import HTTPException

from revoshop.extensions import db


def error_response(message, status):
    return jsonify({"error": message}), status


def register_error_handlers(app):
    """Catch whatever the routes do not handle themselves."""

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return error_response(error.description, error.code)

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):
        db.session.rollback()
        app.logger.warning("Integrity error: %s", error.orig)
        return error_response("The request conflicts with existing data", 409)

    @app.errorhandler(DataError)
    def handle_data_error(error):
        db.session.rollback()
        app.logger.warning("Data error: %s", error.orig)
        return error_response("A value is out of the allowed range", 400)

    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error):
        db.session.rollback()
        app.logger.error("Database error", exc_info=error)
        status = 503 if isinstance(error, OperationalError) else 500
        return error_response("A database error occurred. Please try again.", status)
