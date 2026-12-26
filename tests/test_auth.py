import pytest

from tests.conftest import PASSWORD


def test_login_returns_the_user(client):
    response = client.post("/auth/login", json={"email": "ANI@example.com", "password": PASSWORD})
    body = response.get_json()
    assert response.status_code == 200
    assert (body["user"]["id"], body["user"]["username"]) == (1, "ani")
    assert "password_hash" not in body["user"]


def test_login_after_register(client):
    account = {"username": "citra", "email": "citra@example.com", "password": " spaces kept "}
    client.post("/users", json=account)
    assert client.post("/auth/login", json=account).status_code == 200
    trimmed = {**account, "password": "spaces kept"}
    assert client.post("/auth/login", json=trimmed).status_code == 401


def test_login_failures_look_identical(client):
    wrong = client.post("/auth/login", json={"email": "ani@example.com", "password": "wrong"})
    unknown = client.post("/auth/login", json={"email": "no@example.com", "password": "wrong"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.get_json() == unknown.get_json() == {"error": "Invalid email or password"}


@pytest.mark.parametrize("body", [{"email": "ani@example.com"}, {"password": "x"}, {"email": 1, "password": "x"}, {}])
def test_login_missing_field_returns_400(client, body):
    assert client.post("/auth/login", json=body).status_code == 400
