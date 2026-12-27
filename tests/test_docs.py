import re

SKIPPED_ROUTES = {"/", "/static/{filename}"}


def test_home_page_shows_the_interactive_documentation(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert b"swagger-ui" in response.data
    assert b"/static/openapi.json" in response.data


def test_documentation_describes_every_route_and_nothing_else(app, client):
    routes = set()
    for rule in app.url_map.iter_rules():
        path = re.sub(r"<(?:\w+:)?(\w+)>", r"{\1}", rule.rule)
        if path not in SKIPPED_ROUTES:
            routes |= {(path, method) for method in rule.methods - {"HEAD", "OPTIONS"}}

    paths = client.get("/static/openapi.json").get_json()["paths"]
    documented = {(path, method.upper()) for path, item in paths.items() for method in item}
    assert documented == routes


def test_example_bodies_in_the_documentation_are_accepted(client):
    """The examples are what a visitor sends first, so they must be valid."""
    paths = client.get("/static/openapi.json").get_json()["paths"]
    for path, status in (("/users", 201), ("/categories", 201), ("/products", 201), ("/orders", 201)):
        body = paths[path]["post"]["requestBody"]["content"]["application/json"]["example"]
        response = client.post(path, json=body)
        assert response.status_code == status, response.get_json()


def test_browsers_on_other_sites_may_read_the_api(client):
    origin = "https://shop.example.com"
    response = client.get("/products", headers={"Origin": origin})
    assert response.headers["Access-Control-Allow-Origin"] in ("*", origin)
