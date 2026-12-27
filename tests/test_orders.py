import pytest


def place_order(client, items=((1, 2), (3, 5)), user_id=1):
    body = {
        "user_id": user_id,
        "items": [{"product_id": product, "quantity": quantity} for product, quantity in items],
    }
    return client.post("/orders", json=body)


def stock(client, product_id):
    return client.get(f"/products/{product_id}").get_json()["stock"]


def test_create_order_returns_items_total_and_reduces_stock(client):
    response = place_order(client)
    body = response.get_json()
    assert response.status_code == 201
    assert (body["user_id"], body["status"]) == (1, "pending")
    assert body["total"] == 2 * 725000 + 5 * 68500
    assert [(item["product"]["name"], item["quantity"]) for item in body["items"]] == [
        ("Keyboard", 2),
        ("Notebook", 5),
    ]
    assert (stock(client, 1), stock(client, 3)) == (8, 95)
    assert client.get(f"/orders/{body['id']}").get_json() == body


def test_create_order_ignores_a_price_from_the_client(client):
    items = [{"product_id": 1, "quantity": 1, "unit_price": 1}]
    body = client.post("/orders", json={"user_id": 1, "items": items}).get_json()
    assert body["total"] == 725000


@pytest.mark.parametrize(
    "body, status, message",
    [
        ({"items": [{"product_id": 1, "quantity": 1}]}, 400, "user_id"),
        ({"user_id": "1", "items": [{"product_id": 1, "quantity": 1}]}, 400, "user_id"),
        ({"user_id": 1}, 400, "items"),
        ({"user_id": 1, "items": []}, 400, "items"),
        ({"user_id": 1, "items": [5]}, 400, "item 1"),
        ({"user_id": 1, "items": [{"product_id": 1}]}, 400, "quantity"),
        ({"user_id": 1, "items": [{"product_id": 1, "quantity": True}]}, 400, "quantity"),
        ({"user_id": 1, "items": [{"product_id": 1, "quantity": 0}]}, 422, "quantity"),
        ({"user_id": 1, "items": [{"product_id": 1, "quantity": 1}] * 2}, 422, "twice"),
        ({"user_id": 99, "items": [{"product_id": 1, "quantity": 1}]}, 404, "User 99"),
        ({"user_id": 1, "items": [{"product_id": 99, "quantity": 1}]}, 404, "Product 99"),
    ],
)
def test_create_order_invalid_body_is_rejected(client, body, status, message):
    response = client.post("/orders", json=body)
    assert response.status_code == status
    assert message in response.get_json()["error"]
    assert client.get("/orders?user_id=1").get_json() == []


def test_create_order_without_enough_stock_changes_nothing(client):
    response = place_order(client, items=((1, 1), (2, 6)))
    assert response.status_code == 409
    assert "6 requested, 5 available" in response.get_json()["error"]
    assert (stock(client, 1), stock(client, 2)) == (10, 5)
    assert client.get("/orders?user_id=1").get_json() == []


def test_create_order_can_take_the_last_item(client):
    assert place_order(client, items=((2, 5),)).status_code == 201
    assert stock(client, 2) == 0


def test_list_orders_returns_only_the_orders_of_that_user(client):
    first = place_order(client).get_json()
    place_order(client, user_id=2)
    response = client.get("/orders?user_id=1")
    assert response.status_code == 200
    assert response.get_json() == [first]


def test_list_orders_without_a_user_returns_the_full_list(client):
    assert client.get("/orders").get_json() == []
    placed = [place_order(client).get_json(), place_order(client, user_id=2).get_json()]
    response = client.get("/orders")
    assert response.status_code == 200
    assert response.get_json() == placed


@pytest.mark.parametrize(
    "query, status, message",
    [
        ("?user_id=abc", 400, "user_id must be an integer"),
        ("?user_id=", 400, "user_id must be an integer"),
        ("?user_id=99", 404, "User 99 not found"),
    ],
)
def test_list_orders_with_an_invalid_user_is_rejected(client, query, status, message):
    response = client.get(f"/orders{query}")
    assert response.status_code == status
    assert message in response.get_json()["error"]


@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_unknown_order_returns_404(client, method):
    response = getattr(client, method)("/orders/9999", json={"status": "paid"})
    assert response.status_code == 404
    assert response.get_json() == {"error": "Order 9999 not found"}


def test_old_order_keeps_its_price_when_the_product_changes(client):
    order_id = place_order(client, items=((1, 1),)).get_json()["id"]
    client.put("/products/1", json={"price": 1})
    order = client.get(f"/orders/{order_id}").get_json()
    assert (order["total"], order["items"][0]["unit_price"]) == (725000, 725000)
    assert "price" not in order["items"][0]["product"]


def test_update_order_items_replaces_them_and_adjusts_stock(client):
    order_id = place_order(client, items=((1, 2), (3, 5))).get_json()["id"]
    body = {"items": [{"product_id": 1, "quantity": 10}, {"product_id": 2, "quantity": 1}]}
    response = client.put(f"/orders/{order_id}", json=body)
    assert response.status_code == 200
    saved = client.get(f"/orders/{order_id}").get_json()
    assert [(item["product"]["id"], item["quantity"]) for item in saved["items"]] == [(1, 10), (2, 1)]
    assert [stock(client, product) for product in (1, 2, 3)] == [0, 4, 100]


def test_update_order_items_beyond_stock_changes_nothing(client):
    before = place_order(client, items=((1, 2),)).get_json()
    body = {"items": [{"product_id": 1, "quantity": 11}]}
    assert client.put(f"/orders/{before['id']}", json=body).status_code == 409
    assert client.get(f"/orders/{before['id']}").get_json() == before
    assert stock(client, 1) == 8


def test_update_order_status_follows_the_allowed_steps(client):
    order_id = place_order(client).get_json()["id"]
    for status in ("paid", "shipped", "completed"):
        response = client.put(f"/orders/{order_id}", json={"status": status})
        assert response.status_code == 200
        assert response.get_json()["status"] == status
    response = client.put(f"/orders/{order_id}", json={"status": "pending"})
    assert response.status_code == 409
    assert "from completed to pending" in response.get_json()["error"]


def test_cancel_order_returns_stock_once(client):
    order_id = place_order(client, items=((1, 4),)).get_json()["id"]
    client.put(f"/orders/{order_id}", json={"status": "cancelled"})
    assert stock(client, 1) == 10
    client.delete(f"/orders/{order_id}")
    assert stock(client, 1) == 10


def test_update_items_of_a_paid_order_returns_409(client):
    order_id = place_order(client).get_json()["id"]
    client.put(f"/orders/{order_id}", json={"status": "paid"})
    body = {"items": [{"product_id": 1, "quantity": 1}]}
    assert client.put(f"/orders/{order_id}", json=body).status_code == 409


@pytest.mark.parametrize(
    "body, status",
    [({}, 400), ({"note": "x"}, 400), ({"items": []}, 400), ({"status": "lost"}, 422), ({"status": []}, 422)],
)
def test_update_order_invalid_body_is_rejected(client, body, status):
    order_id = place_order(client).get_json()["id"]
    assert client.put(f"/orders/{order_id}", json=body).status_code == status


def test_delete_order_removes_it_and_returns_stock(client):
    order_id = place_order(client, items=((1, 3),)).get_json()["id"]
    assert client.delete(f"/orders/{order_id}").status_code == 200
    assert client.get(f"/orders/{order_id}").status_code == 404
    assert stock(client, 1) == 10


def test_delete_shipped_order_does_not_return_stock(client):
    order_id = place_order(client, items=((1, 3),)).get_json()["id"]
    for status in ("paid", "shipped"):
        client.put(f"/orders/{order_id}", json={"status": status})
    client.delete(f"/orders/{order_id}")
    assert stock(client, 1) == 7


def test_product_can_be_deleted_only_after_its_order_is_finished(client):
    order_id = place_order(client, items=((1, 1),)).get_json()["id"]
    assert client.delete("/products/1").status_code == 409
    for status in ("paid", "shipped", "completed"):
        client.put(f"/orders/{order_id}", json={"status": status})
    assert client.delete("/products/1").status_code == 200
    assert client.get("/products/1").status_code == 404
    items = client.get(f"/orders/{order_id}").get_json()["items"]
    assert items[0]["product"]["name"] == "Keyboard"
