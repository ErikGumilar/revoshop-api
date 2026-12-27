# Evidence

Screenshots taken from the running application, pgAdmin 4, and Postman.

## Checkpoint 1: database

**PostgreSQL is installed, and the `postgres` superuser needs its password**

```text
$ psql --version
psql (PostgreSQL) 19.0

$ psql -h localhost -U postgres -w -c "SELECT 1"      # -w: never ask for the password
psql: error: connection to server at "localhost" (::1), port 5432 failed: fe_sendauth: no password supplied
```

**The database is created through pgAdmin, and appears in the server tree**

![Create database](screenshots/checkpoint-1/01-create-database-pgadmin.jpg)
![Server tree](screenshots/checkpoint-1/02-database-in-server-tree.jpg)

**All tables, columns, keys, and relationships**

![ERD](screenshots/checkpoint-1/03-erd-pgadmin.jpg)

## Checkpoint 2: Flask and SQLAlchemy

**Hardcoded product routes**

![GET /products](screenshots/checkpoint-2/04-postman-get-products.jpg)
![GET /products/2](screenshots/checkpoint-2/05-postman-get-product-by-id.jpg)

**Register a user, fetch that user, and the not-found case**

![POST /users](screenshots/checkpoint-2/06-postman-register-user.jpg)
![GET /users/12](screenshots/checkpoint-2/07-postman-get-user.jpg)
![GET /users/9999](screenshots/checkpoint-2/08-postman-get-user-not-found.jpg)

**The `role` column is added by a migration, and the existing rows stay the same**

Before:

![Before](screenshots/checkpoint-2/01-users-before-role-migration.jpg)

After:

![After](screenshots/checkpoint-2/02-users-after-role-migration.jpg)

**Orders linked to several products through `order_items`** (order 16 was created by `flask demo-order`)

![order_items](screenshots/checkpoint-2/03-order-items-many-to-many.jpg)

## Checkpoint 3: complete API

**Create, update, read, and delete a product in Postman, and the deletion guard**

![POST /products](screenshots/checkpoint-3/01-postman-post-product.jpg)
![PUT /products/23](screenshots/checkpoint-3/03-postman-put-product.jpg)
![GET /products/23](screenshots/checkpoint-3/02-postman-get-product.jpg)
![DELETE /products/23](screenshots/checkpoint-3/04-postman-delete-product.jpg)
![DELETE /products/7 is refused](screenshots/checkpoint-3/05-postman-delete-blocked.jpg)

**Tables and constraints in pgAdmin**

![Tables and constraints](screenshots/checkpoint-3/06-pgadmin-tables-and-constraints.jpg)

**Load simulation from 50 to 200 users:** see [the results](load-test.md).

**Automated tests of every category endpoint**, for valid and for invalid requests:

```text
$ python -m pytest tests/test_categories.py
32 passed
```

## Final: deployment

Live API: <https://revoshop-api.vercel.app>

**Create, read, update, and delete a product through the public URL in Postman**

![POST /products](screenshots/final/01-live-post-product.jpg)
![GET /products/26](screenshots/final/02-live-get-product.jpg)
![PUT /products/26](screenshots/final/03-live-put-product.jpg)
![DELETE /products/26](screenshots/final/04-live-delete-product.jpg)

**The deletion guard also works online:** product 7 is in an active order

![DELETE /products/7 is refused](screenshots/final/05-live-delete-blocked.jpg)

**The hosted database on Neon, with all tables**

![Tables of the hosted database](screenshots/final/06-hosted-database-tables.jpg)

**The foreign keys in the hosted database**

![Foreign keys of the hosted database](screenshots/final/07-hosted-foreign-keys.jpg)

**The migrations ran during the deployment** (from the build log on Vercel):

```text
Running "python -m flask db upgrade && python -m flask seed"
INFO  [alembic.runtime.migration] Running upgrade  -> 0001_initial, create initial tables
INFO  [alembic.runtime.migration] Running upgrade 0001_initial -> 0002_user_role, add role to users
Sample data loaded.
```

**The interactive documentation**

![Documentation page](screenshots/final/08-live-documentation.jpg)

**The whole Postman collection against the live API:** 23 requests, 36 checks, 0 failures, 0.36 seconds per request on average.

| Request | Sent | Response | Checks passed |
|---|---|---|---|
| Register a user | `POST /users` | 201 Created | 2 |
| Log in | `POST /auth/login` | 200 OK | 2 |
| Log in with a wrong password | `POST /auth/login` | 401 Unauthorized | 1 |
| Get the user | `GET /users/12` | 200 OK | 1 |
| Create a category | `POST /categories` | 201 Created | 1 |
| List categories | `GET /categories` | 200 OK | 2 |
| Update the category | `PUT /categories/10` | 200 OK | 2 |
| Create a product | `POST /products` | 201 Created | 2 |
| Create a product with a negative price | `POST /products` | 422 Unprocessable Entity | 1 |
| List products | `GET /products` | 200 OK | 2 |
| Get the product | `GET /products/27` | 200 OK | 1 |
| Update the product | `PUT /products/27` | 200 OK | 2 |
| Get the category with its products | `GET /categories/10` | 200 OK | 2 |
| Place an order | `POST /orders` | 201 Created | 2 |
| List my orders | `GET /orders?user_id=12` | 200 OK | 2 |
| List every order | `GET /orders` | 200 OK | 2 |
| Get the order with its items | `GET /orders/20` | 200 OK | 2 |
| Update the order | `PUT /orders/20` | 200 OK | 2 |
| Delete a product that has an active order | `DELETE /products/27` | 409 Conflict | 1 |
| Delete the order | `DELETE /orders/20` | 200 OK | 1 |
| Delete the product | `DELETE /products/27` | 200 OK | 1 |
| The product is gone | `GET /products/27` | 404 Not Found | 1 |
| Delete the category | `DELETE /categories/10` | 200 OK | 1 |

**Stock stays correct when customers order at the same moment.** Eight customers ordered the last 3 units of a product together: 3 orders succeeded, 5 received `409 Conflict`, and the stock ended at 0.
