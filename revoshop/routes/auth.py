from flask import Blueprint, jsonify

from revoshop.errors import error_response
from revoshop.extensions import db
from revoshop.helpers import read_json
from revoshop.models import User
from revoshop.validators import validate_login

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["POST"])
def login():
    """Check the credentials and return the user.

    There is no session or token in this project: the client keeps the
    returned id and sends it as user_id to the order endpoints.
    """
    data = read_json()
    message, status = validate_login(data)
    if message:
        return error_response(message, status)

    email = data["email"].strip().lower()
    user = db.session.scalar(db.select(User).filter_by(email=email))
    # One message for both cases, so nobody can find out which emails exist.
    if user is None or not user.check_password(data["password"]):
        return error_response("Invalid email or password", 401)
    return jsonify({"message": "Login successful", "user": user.to_dict()}), 200
