# RevoShop API

Backend for RevoShop, an online store: users, categories, products, orders, and the order items that link orders to products.

This repository grows over three checkpoints: the PostgreSQL database (1), the Flask and SQLAlchemy layer (2), and the complete API (3).

## Database files

| File | Purpose |
|---|---|
| `database/schema.sql` | Creates the five tables with keys, constraints, and indexes |
| `database/seed.sql` | Fills every table with varied sample data |
| `database/queries.sql` | Example queries, including `WHERE` + `ORDER BY` + `LIMIT` |
| `docs/erd.md` | Entity relationship diagram and design decisions |

## Set up the database locally

You need PostgreSQL 14 or newer with pgAdmin 4. Check the installation:

```bash
psql --version
```

1. **Create the database.** In pgAdmin, connect to your server, right-click **Databases**, choose **Create > Database...**, enter `revoshop_db`, and save.
2. **Create the tables.** Run this from the repository folder and enter the password you chose for `postgres` during installation:

   ```bash
   psql -h localhost -U postgres -d revoshop_db -f database/schema.sql
   ```

3. **Load the sample data.** This empties the five tables first, so it is safe to repeat on a development database:

   ```bash
   psql -h localhost -U postgres -d revoshop_db -f database/seed.sql
   ```

4. **Try the queries:**

   ```bash
   psql -h localhost -U postgres -d revoshop_db -f database/queries.sql
   ```

Without `psql`, open each file in the pgAdmin Query Tool for `revoshop_db` and press F5, in the same order.

**Check the result:** `users` has 8 rows, `categories` 6, `products` 22, `orders` 14, and `order_items` 28.

## Run the application

You need Python 3.11 or newer.

```bash
python -m venv venv
source venv/Scripts/activate      # Windows Git Bash; macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # then edit .env: database password and SECRET_KEY
```

Bring the database to the latest version. Pick the line that matches your database:

```bash
flask db upgrade                                        # empty database
flask db stamp 0001_initial && flask db upgrade         # created from database/schema.sql
```

Start the server and check the connection at <http://127.0.0.1:5000/health/db>:

```bash
flask run
```

| Command | Purpose |
|---|---|
| `flask demo-order` | Creates one order linked to three products through `order_items` |
| `flask db history` | Lists the migrations |
| `flask db check` | Confirms that the models and the database match |

## Project structure

```text
app.py                  Entry point for flask run
revoshop/
  __init__.py           create_app(): wires everything together
  config.py             Settings from environment variables and .env
  extensions.py         db (SQLAlchemy) and migrate (Flask-Migrate)
  models/               One file per table; order_items is a db.Table()
  routes/               One blueprint per resource
  validators.py         Input checks
  errors.py             JSON error responses
  cli.py                Extra flask commands
migrations/             Database history: 0001 tables, 0002 users.role
database/               SQL files from checkpoint 1
docs/                   ERD, evidence, and screenshots
```

## Routes in checkpoint 2

| Method and path | Result |
|---|---|
| `GET /products` | Hardcoded product list (warm-up, no database) |
| `GET /products/<id>` | One hardcoded product, or 404 |
| `POST /users` | Registers a user: `username`, `email`, `password` |
| `GET /users/<id>` | One user, or 404 |
