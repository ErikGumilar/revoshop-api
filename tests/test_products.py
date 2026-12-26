import pytest

from revoshop.extensions import db
from revoshop.models import Order, Product, order_items

NEW_PRODUCT = {"name": "Mouse", "price": 150000, "category_id": 1, "stock": 7}


def add_order(app, product_id, status):
    with app.app_context():
        order = Order(user_id=1, status=status)
        db.session.add(order)
        db.session.flush()
        db.session.execute(
            db.insert(order_items).values(
                order_id=order.id, product_id=product_id, quantity=1, unit_price=100
            )
        )
        db.session.commit()


def test_list_products(client):
    response = client.get("/products")
    assert response.status_code == 200
    assert [item["name"] for item in response.get_json()] == ["Keyboard", "Charger", "Notebook"]


def test_get_product(client):
    body = client.get("/products/1").get_json()
    assert body["name"] == "Keyboard"
    assert body["price"] == 725000
    assert body["category"] == "Electronics"


def test_create_product_returns_201_and_is_saved(client):
    response = client.post("/products", json=NEW_PRODUCT)
    body = response.get_json()
    assert response.status_code == 201
    assert body["stock"] == 7
    assert client.get(f"/products/{body['id']}").get_json() == body


def test_create_product_stock_defaults_to_zero(client):
    body = {key: value for key, value in NEW_PRODUCT.items() if key != "stock"}
    assert client.post("/products", json=body).get_json()["stock"] == 0


@pytest.mark.parametrize("field", ["name", "price", "category_id"])
def test_create_product_missing_field_returns_400(client, field):
    body = {key: value for key, value in NEW_PRODUCT.items() if key != field}
    response = client.post("/products", json=body)
    assert response.status_code == 400
    assert field in response.get_json()["error"]


INVALID_VALUES = [
    ({"name": "   "}, 400),
    ({"name": 5}, 400),
    ({"name": "x" * 151}, 422),
    ({"price": "150000"}, 400),
    ({"price": True}, 400),
    ({"price": -1}, 422),
    ({"price": 10.999}, 422),
    ({"price": 10**11}, 422),
    ({"stock": 1.5}, 400),
    ({"stock": -1}, 422),
    ({"stock": 2**31}, 422),
    ({"description": 5}, 400),
    ({"category_id": "1"}, 400),
    ({"category_id": 999}, 404),
]


@pytest.mark.parametrize("change, expected", INVALID_VALUES)
def test_create_product_rejects_invalid_values(client, change, expected):
    response = client.post("/products", json={**NEW_PRODUCT, **change})
    assert response.status_code == expected
    assert response.get_json()["error"]
    assert len(client.get("/products").get_json()) == 3


@pytest.mark.parametrize("change, expected", INVALID_VALUES)
def test_update_product_rejects_invalid_values(client, change, expected):
    before = client.get("/products/1").get_json()
    assert client.put("/products/1", json=change).status_code == expected
    assert client.get("/products/1").get_json() == before


@pytest.mark.parametrize("body", [None, [], {}, "text"])
def test_create_product_needs_a_json_object(client, body):
    assert client.post("/products", json=body).status_code == 400


def test_create_product_broken_json_returns_400(client):
    response = client.post("/products", data="{oops", content_type="application/json")
    assert response.status_code == 400
    assert "JSON" in response.get_json()["error"]


def test_update_product_changes_only_the_sent_fields(client):
    response = client.put("/products/1", json={"price": 0, "stock": 3})
    assert response.status_code == 200
    saved = client.get("/products/1").get_json()
    assert (saved["name"], saved["price"], saved["stock"]) == ("Keyboard", 0, 3)


def test_update_product_ignores_protected_fields(client):
    client.put("/products/1", json={"name": "Keyboard 2", "id": 50, "is_active": False})
    assert client.get("/products/1").get_json()["name"] == "Keyboard 2"


def test_update_product_without_known_fields_returns_400(client):
    response = client.put("/products/1", json={"colour": "red"})
    assert response.status_code == 400
    assert "at least one" in response.get_json()["error"]


@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_unknown_product_returns_404(client, method):
    response = getattr(client, method)("/products/9999", json={"price": 1})
    assert response.status_code == 404
    assert response.get_json() == {"error": "Product 9999 not found"}


def test_delete_product_removes_it(client):
    assert client.delete("/products/3").status_code == 200
    assert client.get("/products/3").status_code == 404
    assert client.delete("/products/3").status_code == 404


@pytest.mark.parametrize("status", ["pending", "paid", "shipped"])
def test_delete_product_in_active_order_returns_409(app, client, status):
    add_order(app, 1, status)
    response = client.delete("/products/1")
    assert response.status_code == 409
    assert "1 active order" in response.get_json()["error"]
    assert client.get("/products/1").status_code == 200


@pytest.mark.parametrize("status", ["completed", "cancelled"])
def test_delete_product_in_finished_order_keeps_history(app, client, status):
    add_order(app, 1, status)
    assert client.delete("/products/1").status_code == 200
    assert client.get("/products/1").status_code == 404
    assert "Keyboard" not in [item["name"] for item in client.get("/products").get_json()]
    with app.app_context():
        assert db.session.get(Product, 1) is not None
