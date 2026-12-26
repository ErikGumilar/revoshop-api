# Load simulation

Result of `loadtest/locustfile.py` on 26 December 2026: a Flask development server and PostgreSQL 19 on one laptop, with a separate database built by `flask db upgrade` and `database/seed.sql`.

The simulation starts with 50 users and grows to 100, 150, and 200. Each user logs in, browses products and categories, looks at their orders, and sometimes places an order and deletes it again.

**4,613 requests, 0 failures, no configuration errors.**

## Per stage

| Users | Requests | Failures | Median, last 10 s | 95%, last 10 s |
|---|---|---|---|---|
| 50 | 387 | 0 | 14 ms | 270 ms |
| 100 | 759 | 0 | 14 ms | 210 ms |
| 150 | 1,106 | 0 | 13 ms | 190 ms |
| 200 | 2,268 | 0 | 13 ms | 180 ms |

## Per endpoint

| Request | Count | Failures | Median | 95% | Slowest |
|---|---|---|---|---|---|
| `POST /auth/login` | 200 | 0 | 230 ms | 330 ms | 387 ms |
| `GET /categories` | 504 | 0 | 10 ms | 150 ms | 248 ms |
| `GET /categories/<id>` | 504 | 0 | 11 ms | 87 ms | 159 ms |
| `POST /orders` | 229 | 0 | 25 ms | 190 ms | 289 ms |
| `DELETE /orders/<id>` | 229 | 0 | 13 ms | 93 ms | 257 ms |
| `GET /orders?user_id=<id>` | 493 | 0 | 14 ms | 110 ms | 253 ms |
| `GET /products` | 1,231 | 0 | 11 ms | 130 ms | 265 ms |
| `GET /products/<id>` | 1,223 | 0 | 12 ms | 140 ms | 247 ms |

Login is the slowest request on purpose: the password hash is designed to be expensive to compute.

After the run, the number of orders and the stock of every ordered product were the same as before it.

## Simultaneous orders

Thirty customers tried to buy the last 6 units of one product at the same moment. Six orders succeeded, 24 received `409 Conflict`, and the stock ended at exactly 0. This works because `revoshop/stock.py` locks the product rows.
