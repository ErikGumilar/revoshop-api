"""PostgreSQL text cannot hold a NUL character or half of a surrogate pair."""
import pytest


@pytest.mark.parametrize("text", ["bad\x00text", "bad\ud800text"])
@pytest.mark.parametrize(
    "method, path, body, field",
    [
        ("post", "/categories", {"name": "Garden"}, "name"),
        ("post", "/categories", {"name": "Garden", "description": "x"}, "description"),
        ("put", "/products/1", {"name": "x"}, "name"),
        ("post", "/users", {"username": "citra", "email": "c@example.com", "password": "rahasia-123"}, "username"),
        ("post", "/users", {"username": "citra", "email": "c@example.com", "password": "rahasia-123"}, "password"),
        ("post", "/auth/login", {"email": "ani@example.com", "password": "x"}, "email"),
    ],
)
def test_unstorable_text_returns_400(client, method, path, body, field, text):
    response = getattr(client, method)(path, json={**body, field: text})
    assert response.status_code == 400
    assert response.get_json() == {"error": f"{field} contains a character that cannot be stored"}
