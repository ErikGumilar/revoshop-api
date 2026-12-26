# Evidence

Screenshots taken from the running application, pgAdmin 4, and Postman.

## Checkpoint 1: database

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
