"""RevoShop application factory."""
from flask import Flask, jsonify
from flask_cors import CORS
from sqlalchemy import text

from revoshop.config import load_config
from revoshop.errors import register_error_handlers
from revoshop.extensions import db, migrate


def create_app(config=None):
    """Build the app. Tests pass their own config; otherwise .env is used."""
    app = Flask(__name__)
    app.config.from_mapping(load_config() if config is None else config)

    # Same effect as db = SQLAlchemy(app), split so models can import db.
    db.init_app(app)
    migrate.init_app(app, db)
    # Let frontend applications on other domains call the API from the browser.
    CORS(app)

    from revoshop.cli import register_commands
    from revoshop.routes.auth import auth_bp
    from revoshop.routes.categories import categories_bp
    from revoshop.routes.home import home_bp
    from revoshop.routes.orders import orders_bp
    from revoshop.routes.products import products_bp
    from revoshop.routes.users import users_bp

    for blueprint in (home_bp, auth_bp, categories_bp, orders_bp, products_bp, users_bp):
        app.register_blueprint(blueprint)
    register_error_handlers(app)
    register_commands(app)

    @app.route("/health/db")
    def database_health():
        """Run a real query: SQLAlchemy does not connect until the first one."""
        database = db.session.scalar(text("SELECT current_database()"))
        return jsonify({"status": "ok", "database": database}), 200

    return app
