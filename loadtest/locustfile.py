"""Load simulation: 50 users at first, then 100, 150, and finally 200.

Run it against a separate database, never against real data:

    locust -f loadtest/locustfile.py --headless --host http://127.0.0.1:5000

The accounts come from database/seed.sql.
"""
import random

from locust import HttpUser, LoadTestShape, between, task

USERNAMES = (
    "ani_lestari", "budi_santoso", "citra_dewi", "dimas_pratama",
    "eka_wulandari", "fajar_nugroho", "gita_permata", "hendra_wijaya",
)
PRODUCT_IDS = (1, 2, 3, 5, 6, 7, 10, 14, 16, 20)
WELL_STOCKED_IDS = (3, 16, 20)


class Shopper(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        email = random.choice(USERNAMES).replace("_", ".") + "@example.com"
        credentials = {"email": email, "password": "RevoShop123!"}
        self.user_id = self.client.post("/auth/login", json=credentials).json()["user"]["id"]

    @task(5)
    def browse_products(self):
        self.client.get("/products")

    @task(5)
    def view_product(self):
        self.client.get(f"/products/{random.choice(PRODUCT_IDS)}", name="/products/<id>")

    @task(2)
    def browse_category(self):
        self.client.get("/categories")
        self.client.get(f"/categories/{random.randint(1, 5)}", name="/categories/<id>")

    @task(2)
    def view_my_orders(self):
        self.client.get("/orders", params={"user_id": self.user_id}, name="/orders?user_id=<id>")

    @task(1)
    def order_and_change_mind(self):
        """Write to the database, then delete the order so the stock returns."""
        item = {"product_id": random.choice(WELL_STOCKED_IDS), "quantity": 1}
        response = self.client.post("/orders", json={"user_id": self.user_id, "items": [item]})
        if response.status_code == 201:
            self.client.delete(f"/orders/{response.json()['id']}", name="/orders/<id>")


class GradualGrowth(LoadTestShape):
    """(end of the stage in seconds, number of users, users started per second)"""

    stages = ((12, 50, 25), (24, 100, 25), (36, 150, 25), (55, 200, 25))

    def tick(self):
        elapsed = self.get_run_time()
        for end, users, spawn_rate in self.stages:
            if elapsed < end:
                return users, spawn_rate
        return None
