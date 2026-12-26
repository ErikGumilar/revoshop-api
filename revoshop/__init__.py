"""RevoShop application factory."""
from flask import Flask, jsonify
from sqlalchemy import text

from revoshop.config import load_config
from revoshop.extensions import db, migrate


def create_app():
    app = Flask(__name__)
    app.config.from_mapping(load_config())

    # Same effect as db = SQLAlchemy(app), split so models can import db.
    db.init_app(app)
    migrate.init_app(app, db)

    from revoshop import models  # noqa: F401  (registers the tables)
    from revoshop.routes.products import products_bp

    app.register_blueprint(products_bp)

    @app.route("/health/db")
    def database_health():
        """Run a real query: SQLAlchemy does not connect until the first one."""
        database = db.session.scalar(text("SELECT current_database()"))
        return jsonify({"status": "ok", "database": database}), 200

    return app
