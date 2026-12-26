from flask import Blueprint, jsonify

from revoshop.errors import error_response
from revoshop.extensions import db
from revoshop.helpers import commit_or_error, read_json
from revoshop.models import User
from revoshop.validators import validate_registration

users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.route("", methods=["POST"])
def register_user():
    data = read_json()
    message, status = validate_registration(data)
    if message:
        return error_response(message, status)

    # The role is never read from the request, or anyone could become admin.
    user = User(username=data["username"].strip(), email=data["email"].strip().lower())
    user.set_password(data["password"])
    db.session.add(user)
    failure = commit_or_error("username or email is already registered")
    if failure:
        return failure
    return jsonify(user.to_dict()), 201


@users_bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return error_response(f"User {user_id} not found", 404)
    return jsonify(user.to_dict()), 200
