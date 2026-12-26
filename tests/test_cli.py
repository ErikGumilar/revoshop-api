def test_demo_order_links_three_products(app, client):
    result = app.test_cli_runner().invoke(args=["demo-order", "--username", "ani"])
    assert result.exit_code == 0, result.output
    [order] = client.get("/orders?user_id=1").get_json()
    assert [item["product"]["id"] for item in order["items"]] == [1, 2, 3]
    assert client.get("/products/3").get_json()["stock"] == 97


def test_demo_order_unknown_user_explains_what_to_do(app):
    result = app.test_cli_runner().invoke(args=["demo-order", "--username", "nobody"])
    assert result.exit_code == 1
    assert "seed.sql" in result.output
