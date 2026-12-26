"""Shared fixtures. Every test starts with a new, freshly filled database.

Tests use SQLite in memory by default, so they need no setup and can never
touch revoshop_db. To run them on PostgreSQL, set TEST_DATABASE_URL to a
database whose name ends in _test: all of its tables are dropped.
"""
import os
import sqlite3

import pytest
from sqlalchemy import event
from sqlalchemy.engine import Engine, make_url
from werkzeug.security import generate_password_hash

from revoshop import create_app
from revoshop.extensions import db
from revoshop.models import Category, Product, User

DATABASE_URL = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")
PASSWORD = "test-password-1"
PASSWORD_HASH = generate_password_hash(PASSWORD)  # slow on purpose, so done once


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(connection, _record):
    """SQLite ignores foreign keys unless asked."""
    if isinstance(connection, sqlite3.Connection):
        connection.execute("PRAGMA foreign_keys=ON")


@pytest.fixture
def app():
    url = make_url(DATABASE_URL)
    if url.get_backend_name() != "sqlite" and not url.database.endswith("_test"):
        pytest.exit("TEST_DATABASE_URL must name a database that ends in _test")

    flask_app = create_app(
        {"TESTING": True, "SECRET_KEY": "test-only", "SQLALCHEMY_DATABASE_URI": DATABASE_URL}
    )
    with flask_app.app_context():
        db.drop_all()
        db.create_all()
        fill_database()
    # The context is closed before the test runs, so each request opens its
    # own session, and a route that forgets to commit is caught.
    yield flask_app
    with flask_app.app_context():
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


def fill_database():
    """Ids: users ani=1, budi=2; categories 1-3; products 1-3."""
    for username in ("ani", "budi"):
        email = f"{username}@example.com"
        db.session.add(User(username=username, email=email, password_hash=PASSWORD_HASH))
        db.session.flush()

    for name in ("Electronics", "Books", "Empty"):
        db.session.add(Category(name=name, description=f"About {name}"))
        db.session.flush()

    for category_id, name, price, stock in (
        (1, "Keyboard", 725000, 10),
        (1, "Charger", 289000, 5),
        (2, "Notebook", 68500, 100),
    ):
        db.session.add(Product(category_id=category_id, name=name, price=price, stock=stock))
        db.session.flush()

    db.session.commit()


@pytest.fixture
def client(app):
    return app.test_client()
