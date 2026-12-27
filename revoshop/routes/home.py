from flask import Blueprint, render_template

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
def documentation():
    """Interactive documentation, built by Swagger UI from static/openapi.json."""
    return render_template("docs.html")
