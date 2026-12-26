import pytest

NEW_USER = {"username": "citra", "email": "Citra@Example.com", "password": "rahasia-123"}


def test_register_returns_201_and_hides_the_password(client):
    response = client.post("/users", json=NEW_USER)
    body = response.get_json()
    assert response.status_code == 201
    assert body["username"] == "citra"
    assert body["email"] == "citra@example.com"
    assert "password" not in body and "password_hash" not in body
    assert client.get(f"/users/{body['id']}").get_json() == body


def test_register_ignores_role_from_the_request(client):
    response = client.post("/users", json={**NEW_USER, "role": "admin"})
    assert response.get_json()["role"] == "customer"


@pytest.mark.parametrize("field", ["username", "email", "password"])
def test_register_missing_field_returns_400(client, field):
    body = {key: value for key, value in NEW_USER.items() if key != field}
    response = client.post("/users", json=body)
    assert response.status_code == 400
    assert field in response.get_json()["error"]


@pytest.mark.parametrize(
    "change", [{"username": "ab"}, {"email": "not-an-email"}, {"password": "short"}]
)
def test_register_invalid_value_returns_422(client, change):
    assert client.post("/users", json={**NEW_USER, **change}).status_code == 422


@pytest.mark.parametrize("change", [{"username": "ani"}, {"email": "ANI@example.com"}])
def test_register_duplicate_returns_409(client, change):
    response = client.post("/users", json={**NEW_USER, **change})
    assert response.status_code == 409
    assert "already registered" in response.get_json()["error"]


def test_get_unknown_user_returns_404(client):
    response = client.get("/users/9999")
    assert response.status_code == 404
    assert response.get_json() == {"error": "User 9999 not found"}
