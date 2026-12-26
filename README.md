# RevoShop API

Backend for RevoShop, an online store: users, categories, products, orders, and the order items that link orders to products.

This repository grows over three checkpoints. Checkpoint 1 covers the PostgreSQL database.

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
