import pytest

from revoshop.extensions import db
from tests.conftest import DATABASE_URL

# seed.sql is written for PostgreSQL.
needs_postgresql = pytest.mark.skipif(
    DATABASE_URL.startswith("sqlite"), reason="set TEST_DATABASE_URL to run this on PostgreSQL"
)


def test_demo_order_links_three_products(app, client):
    result = app.test_cli_runner().invoke(args=["demo-order", "--username", "ani"])
    assert result.exit_code == 0, result.output
    [order] = client.get("/orders?user_id=1").get_json()
    assert [item["product"]["id"] for item in order["items"]] == [1, 2, 3]
    assert client.get("/products/3").get_json()["stock"] == 97


def test_demo_order_unknown_user_explains_what_to_do(app):
    result = app.test_cli_runner().invoke(args=["demo-order", "--username", "nobody"])
    assert result.exit_code == 1
    assert "flask seed" in result.output


def test_seed_leaves_existing_data_alone(app, client):
    before = client.get("/products").get_json()
    result = app.test_cli_runner().invoke(args=["seed"])
    assert result.exit_code == 0, result.output
    assert "nothing was changed" in result.output
    assert client.get("/products").get_json() == before


def test_seed_reset_can_be_cancelled(app, client):
    before = client.get("/products").get_json()
    result = app.test_cli_runner().invoke(args=["seed", "--reset"], input="n\n")
    assert result.exit_code == 1
    assert client.get("/products").get_json() == before


@needs_postgresql
def test_seed_fills_an_empty_database(app, client):
    with app.app_context():
        for table in reversed(db.metadata.sorted_tables):
            db.session.execute(table.delete())
        db.session.commit()
    result = app.test_cli_runner().invoke(args=["seed"])
    assert result.exit_code == 0, result.output
    assert len(client.get("/categories").get_json()) == 6
    assert len(client.get("/orders").get_json()) == 14
    login = {"email": "ani.lestari@example.com", "password": "RevoShop123!"}
    assert client.post("/auth/login", json=login).status_code == 200


@needs_postgresql
def test_seed_reset_replaces_everything(app, client):
    result = app.test_cli_runner().invoke(args=["seed", "--reset"], input="y\n")
    assert result.exit_code == 0, result.output
    assert client.get("/products/1").get_json()["name"] == "Wireless Earbuds Pro"
