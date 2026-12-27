# RevoShop API

## Overview

RevoShop is an online store API. It manages users, products, categories, orders, and order items through a RESTful interface built with Flask and backed by PostgreSQL. Customers register, browse products by category, and place orders; the API keeps prices and stock consistent.

| | |
|---|---|
| **Live API and interactive documentation** | https://revoshop-api.vercel.app |
| **Example** | [GET /products](https://revoshop-api.vercel.app/products), [GET /categories/1](https://revoshop-api.vercel.app/categories/1), [GET /orders/1](https://revoshop-api.vercel.app/orders/1) |
| **Database check** | [GET /health/db](https://revoshop-api.vercel.app/health/db) |

The first request after a quiet period can take a few seconds, because the free database goes to sleep when nobody uses it. The live data is sample data that anyone can change, so do not enter real personal details.

The project was built in steps: database design (tag `checkpoint-1`), the Flask and SQLAlchemy layer (`checkpoint-2`), the complete local API with tests (`checkpoint-3`), and the deployment (`final`).

## Features

- **Full CRUD** for products, categories, and orders, plus user registration and login.
- **Interactive documentation** on the home page, in the style of the [Pet Store API](https://petstore.swagger.io/): open an endpoint, choose **Try it out**, and send a real request.
- **Many-to-many orders and products** through the `order_items` association table, which also stores the quantity and the price at the time of purchase.
- **Data validation** on every write. Messages name the field and the rule that was broken.
- **Error handling with `try/except`** around every commit, with a rollback on failure. Every error is JSON: `{"error": "message"}`.
- **Deletion guard:** a product cannot be deleted while an active order (`pending`, `paid`, or `shipped`) contains it. A product that appears only in finished orders disappears from the shop but stays visible in those orders. A category cannot be deleted while products use it.
- **Safe stock:** an order reduces stock, and cancelling or deleting an unshipped order returns it. Two customers cannot buy the same last item.
- **Migrations** with Flask-Migrate, including one that adds `users.role` to existing data. Every deployment applies new migrations by itself.
- **Ready for a frontend:** CORS lets a web application on another domain call the API.

## Technologies

| Technology | Used for |
|---|---|
| Python 3.11+ and Flask | HTTP API |
| SQLAlchemy with Flask-SQLAlchemy | Models and queries |
| Flask-Migrate | Database migrations |
| PostgreSQL with psycopg 3 | Database and its driver |
| pgAdmin 4 | Creating and inspecting the database |
| pytest | Automated tests |
| python-dotenv | Settings from `.env` |
| gunicorn | Production server for hosts that run a start command |
| Vercel and Neon | Hosting of the API and of the PostgreSQL database |
| Flask-CORS, Swagger UI | Access for browser frontends, and the documentation page |
| Postman, Locust | API tests by hand and load simulation |

## Run the project locally

You need Python 3.11 or newer, Git, and PostgreSQL 14 or newer with pgAdmin 4.

1. **Clone the repository** (use the URL from the green **Code** button on GitHub) and enter its folder:

   ```bash
   git clone <repository-url> revoshop-api
   cd revoshop-api
   ```

2. **Create a virtual environment and install the packages:**

   ```bash
   python -m venv venv
   source venv/Scripts/activate      # Windows Git Bash; macOS/Linux: source venv/bin/activate
   python -m pip install -r requirements.txt
   ```

3. **Create the database.** In pgAdmin, right-click **Databases**, choose **Create > Database...**, enter `revoshop_db`, and save.

4. **Create your settings file,** then edit `.env`: put in your database password and a random `SECRET_KEY`. The file explains each value.

   ```bash
   cp .env.example .env
   ```

5. **Create the tables:**

   ```bash
   flask db upgrade
   ```

   If Windows answers `Permission denied` the first time, it is still checking the new file. Run the command again, or write `python -m flask` instead of `flask`.

6. **Load the sample data.** This only fills an empty database. To start over later, use `flask seed --reset`, which deletes everything first:

   ```bash
   flask seed
   ```

   Every sample account uses the password `RevoShop123!`, for example `ani.lestari@example.com`.

7. **Start the API** and open <http://127.0.0.1:5000> for the documentation page, or <http://127.0.0.1:5000/health/db> to check the database connection:

   ```bash
   flask run
   ```

**Did you create the tables with `database/schema.sql` in checkpoint 1?** Then tell Flask-Migrate that they already exist, and add only what is new:

```bash
flask db stamp 0001_initial
flask db upgrade
```

## Endpoints

| Method and path | Purpose | Success | Main errors |
|---|---|---|---|
| `POST /users` | Register (`username`, `email`, `password`) | 201 | 400, 409, 422 |
| `GET /users/<id>` | Get a user | 200 | 404 |
| `POST /auth/login` | Log in (`email`, `password`) | 200 | 400, 401 |
| `GET /products` | List products | 200 | |
| `GET /products/<id>` | Get a product | 200 | 404 |
| `POST /products` | Create (`name`, `price`, `category_id`; optional `stock`, `description`) | 201 | 400, 404, 422 |
| `PUT /products/<id>` | Update any of those fields | 200 | 400, 404, 422 |
| `DELETE /products/<id>` | Delete, unless an active order contains it | 200 | 404, 409 |
| `GET /categories` | List categories | 200 | |
| `GET /categories/<id>` | Get a category with its products | 200 | 404 |
| `POST /categories` | Create (`name`; optional `description`) | 201 | 400, 409, 422 |
| `PUT /categories/<id>` | Update | 200 | 400, 404, 409, 422 |
| `DELETE /categories/<id>` | Delete, unless products use it | 200 | 404, 409 |
| `POST /orders` | Place an order (`user_id`, `items`) | 201 | 400, 404, 409, 422 |
| `GET /orders?user_id=<id>` | List the orders of the current user; without `user_id`, all orders | 200 | 400, 404 |
| `GET /orders/<id>` | Get an order with its items and product details | 200 | 404 |
| `PUT /orders/<id>` | Change `items` while pending, or move `status` forward | 200 | 400, 404, 409, 422 |
| `DELETE /orders/<id>` | Delete an order | 200 | 404 |
| `GET /health/db` | Check the database connection | 200 | 503 |

**Status codes:** 400 means a field is missing or has the wrong type, 422 means a value breaks a rule, 404 means something does not exist, and 409 means the request conflicts with existing data.

**Order status** moves `pending` → `paid` → `shipped` → `completed`. A pending or paid order can also become `cancelled`.

Example body for `POST /orders`. The server looks up the prices and calculates the total:

```json
{
  "user_id": 1,
  "items": [
    { "product_id": 1, "quantity": 2 },
    { "product_id": 16, "quantity": 1 }
  ]
}
```

**Current user:** this version has no tokens or sessions, as agreed in the assignment. Logging in returns the user, and the client sends that `id` as `user_id`. A real store must take the user from a verified token instead, or anyone could act as someone else.

## Tests

```bash
python -m pytest
```

There are 165 tests. They use a temporary SQLite database, so they need no setup and never touch `revoshop_db`; the 2 tests that need PostgreSQL are skipped there. Every category endpoint has happy-path and error tests in `tests/test_categories.py`.

To run the same tests on PostgreSQL, create an empty database whose name ends in `_test`:

```bash
TEST_DATABASE_URL=postgresql://postgres:your_password@localhost:5432/revoshop_test python -m pytest
```

**Postman:** import `postman/RevoShop.postman_collection.json` and run the collection. Its 23 requests create, read, update, and delete everything from start to finish. To test the live API, change the collection variable `base_url` to `https://revoshop-api.vercel.app`.

**Load simulation:** from 50 to 200 simultaneous users, with no failed requests. See [the results](docs/load-test.md). Run it against a separate database, not `revoshop_db`:

```bash
pip install -r loadtest/requirements.txt
locust -f loadtest/locustfile.py --headless --host http://127.0.0.1:5000
```

## Deployment

Every push to `main` is deployed. Vercel installs `requirements.txt` and then runs the build command from `vercel.json`:

```bash
python -m flask db upgrade && python -m flask seed
```

This applies new migrations to the hosted database and loads the sample data the first time. If a migration fails, the deployment stops and the previous version stays online.

| Setting | Value |
|---|---|
| API | Vercel, Python 3.15 (`.python-version`), entry point `app` in `app.py` |
| Database | Neon PostgreSQL |
| Region | Washington, D.C. for both. One request runs several queries, so the API must be close to its database |
| `DATABASE_URL` | Filled in by the Neon integration |
| `SECRET_KEY` | A random value that is only used in production |
| `FLASK_DEBUG` | Not set, so debug mode is off |

The secrets exist only in the project settings on Vercel, never in this repository.

On a host that runs a start command, such as Render, use `gunicorn app:app` after the same two commands.

## Database

![ERD](docs/screenshots/checkpoint-1/03-erd-pgadmin.jpg)

The [ERD page](docs/erd.md) explains the relationships and the design decisions. The SQL files from checkpoint 1 are in `database/`: `schema.sql`, `seed.sql`, and `queries.sql`.

| Command | Purpose |
|---|---|
| `flask db history` | List the migrations |
| `flask db check` | Confirm that the models and the database match |
| `flask seed` | Load the sample data into an empty database |
| `flask demo-order` | Create one order linked to three products |

## Project structure

```text
app.py                  Entry point for flask run
revoshop/
  __init__.py           create_app(): wires everything together
  config.py             Settings from environment variables and .env
  static/openapi.json   Description of every endpoint, shown on the home page
  extensions.py         db (SQLAlchemy) and migrate (Flask-Migrate)
  models/               One file per table; order_items is a db.Table()
  routes/               One blueprint per resource
  validators.py         Input checks
  stock.py              Keeps product stock in step with orders
  helpers.py            Reading JSON, and committing with try/except
  errors.py             JSON error responses
  cli.py                The seed and demo-order commands
migrations/             0001 creates the tables, 0002 adds users.role
database/               SQL schema, sample data, and queries
tests/                  pytest suite
loadtest/               Locust simulation
postman/                Postman collection
docs/                   ERD, evidence, load-test results, screenshots
vercel.json             Region and build command of the deployment
```

## Screenshots

One product from start to finish on the live API, in Postman. **POST** creates it:

![POST /products](docs/screenshots/final/01-live-post-product.jpg)

**GET** reads it back:

![GET /products/26](docs/screenshots/final/02-live-get-product.jpg)

**PUT** changes its price and stock:

![PUT /products/26](docs/screenshots/final/03-live-put-product.jpg)

**DELETE** removes it:

![DELETE /products/26](docs/screenshots/final/04-live-delete-product.jpg)

**DELETE** is refused for a product in an active order:

![DELETE /products/7 is refused](docs/screenshots/final/05-live-delete-blocked.jpg)

The hosted database with all tables live:

![Tables of the hosted database](docs/screenshots/final/06-hosted-database-tables.jpg)

The local tables and their constraints in pgAdmin:

![Tables in pgAdmin](docs/screenshots/checkpoint-3/06-pgadmin-tables-and-constraints.jpg)

The [evidence page](docs/evidence.md) has all screenshots and the full Postman run.
