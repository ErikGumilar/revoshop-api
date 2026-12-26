"""Every Category endpoint: happy path first, then its error cases."""
import pytest

# Fixture data: 1 Electronics (2 products), 2 Books (1 product), 3 Empty.


# GET /categories


def test_list_categories_returns_all(client):
    response = client.get("/categories")
    assert response.status_code == 200
    assert [item["name"] for item in response.get_json()] == ["Electronics", "Books", "Empty"]


def test_list_categories_when_none_exist_returns_empty_list(client):
    for product_id in (1, 2, 3):
        client.delete(f"/products/{product_id}")
    for category_id in (1, 2, 3):
        client.delete(f"/categories/{category_id}")
    response = client.get("/categories")
    assert response.status_code == 200
    assert response.get_json() == []


def test_list_categories_wrong_method_returns_405(client):
    response = client.delete("/categories")
    assert response.status_code == 405
    assert "not allowed" in response.get_json()["error"]


# GET /categories/<id>


def test_get_category_includes_its_products(client):
    response = client.get("/categories/1")
    body = response.get_json()
    assert response.status_code == 200
    assert (body["id"], body["name"]) == (1, "Electronics")
    assert [product["name"] for product in body["products"]] == ["Keyboard", "Charger"]


def test_get_category_without_products_returns_empty_list(client):
    response = client.get("/categories/3")
    assert response.status_code == 200
    assert response.get_json()["products"] == []


def test_get_unknown_category_returns_404(client):
    response = client.get("/categories/9999")
    assert response.status_code == 404
    assert response.get_json() == {"error": "Category 9999 not found"}


def test_get_category_with_text_id_returns_404_json(client):
    response = client.get("/categories/abc")
    assert response.status_code == 404
    assert response.get_json()["error"]


# POST /categories


def test_create_category_returns_201_and_is_saved(client):
    response = client.post("/categories", json={"name": " Garden ", "description": "Plants"})
    body = response.get_json()
    assert response.status_code == 201
    assert (body["name"], body["description"]) == ("Garden", "Plants")
    assert client.get(f"/categories/{body['id']}").get_json()["name"] == "Garden"


def test_create_category_description_is_optional(client):
    response = client.post("/categories", json={"name": "Garden"})
    assert response.status_code == 201
    assert response.get_json()["description"] is None


@pytest.mark.parametrize(
    "body, status, message",
    [
        ({"description": "No name"}, 400, "name is required"),
        ({"name": ""}, 400, "non-empty"),
        ({"name": "   "}, 400, "non-empty"),
        ({"name": 123}, 400, "string"),
        ({"name": None}, 400, "name is required"),
        ({"name": "x" * 101}, 422, "1 to 100 characters"),
        ({"name": "Garden", "description": 5}, 400, "description must be a string"),
        ({}, 400, "JSON object"),
    ],
)
def test_create_category_invalid_body_is_rejected(client, body, status, message):
    response = client.post("/categories", json=body)
    assert response.status_code == status
    assert message in response.get_json()["error"]
    assert len(client.get("/categories").get_json()) == 3


def test_create_category_name_of_exactly_100_characters_is_accepted(client):
    assert client.post("/categories", json={"name": "x" * 100}).status_code == 201


def test_create_duplicate_category_returns_409(client):
    response = client.post("/categories", json={"name": "Books"})
    assert response.status_code == 409
    assert response.get_json() == {"error": "Category name 'Books' already exists"}


# PUT /categories/<id>


def test_update_category_is_saved(client):
    response = client.put("/categories/2", json={"name": "Literature"})
    assert response.status_code == 200
    assert response.get_json()["name"] == "Literature"
    saved = client.get("/categories/2").get_json()
    assert (saved["name"], saved["description"]) == ("Literature", "About Books")


def test_update_category_can_clear_the_description(client):
    assert client.put("/categories/2", json={"description": None}).status_code == 200
    assert client.get("/categories/2").get_json()["description"] is None


def test_update_unknown_category_returns_404(client):
    response = client.put("/categories/9999", json={"name": "Garden"})
    assert response.status_code == 404
    assert response.get_json() == {"error": "Category 9999 not found"}


@pytest.mark.parametrize(
    "body, status, message",
    [
        ({"name": ""}, 400, "non-empty"),
        ({"name": 7}, 400, "string"),
        ({"name": "x" * 101}, 422, "1 to 100 characters"),
        ({"description": []}, 400, "description must be a string"),
        ({"colour": "red"}, 400, "at least one"),
        ({}, 400, "JSON object"),
    ],
)
def test_update_category_invalid_body_is_rejected(client, body, status, message):
    response = client.put("/categories/2", json=body)
    assert response.status_code == status
    assert message in response.get_json()["error"]
    assert client.get("/categories/2").get_json()["name"] == "Books"


def test_update_category_to_existing_name_returns_409(client):
    response = client.put("/categories/2", json={"name": "Electronics"})
    assert response.status_code == 409
    assert "already exists" in response.get_json()["error"]
    assert client.get("/categories/2").get_json()["name"] == "Books"


# DELETE /categories/<id>


def test_delete_category_removes_it(client):
    response = client.delete("/categories/3")
    assert response.status_code == 200
    assert response.get_json() == {"message": "Category 3 deleted"}
    assert client.get("/categories/3").status_code == 404


def test_delete_category_twice_returns_404(client):
    client.delete("/categories/3")
    response = client.delete("/categories/3")
    assert response.status_code == 404
    assert response.get_json() == {"error": "Category 3 not found"}


def test_delete_category_with_products_returns_409(client):
    response = client.delete("/categories/1")
    assert response.status_code == 409
    assert "2 product(s) still use it" in response.get_json()["error"]
    assert client.get("/categories/1").status_code == 200
