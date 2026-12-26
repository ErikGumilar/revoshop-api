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

## Checkpoint 3: complete API

**Create, update, read, and delete a product in Postman, and the deletion guard**

![POST /products](screenshots/checkpoint-3/01-postman-post-product.jpg)
![PUT /products/23](screenshots/checkpoint-3/03-postman-put-product.jpg)
![GET /products/23](screenshots/checkpoint-3/02-postman-get-product.jpg)
![DELETE /products/23](screenshots/checkpoint-3/04-postman-delete-product.jpg)
![DELETE /products/7 is refused](screenshots/checkpoint-3/05-postman-delete-blocked.jpg)

**Tables and constraints in pgAdmin**

![Tables and constraints](screenshots/checkpoint-3/06-pgadmin-tables-and-constraints.jpg)

**The whole Postman collection, run against the local API**

22 requests and 34 checks, 0 failures:

```text
Folder 1. Users
Sub-folder Register a user
  POST http://127.0.0.1:5000/users [201 CREATED, 340B, 123ms]
  Pass  status is 201
  Pass  password is not returned

Sub-folder Log in
  POST http://127.0.0.1:5000/auth/login [200 OK, 394B, 83ms]
  Pass  status is 200
  Pass  the same user logs in

Sub-folder Log in with a wrong password
  POST http://127.0.0.1:5000/auth/login [401 UNAUTHORIZED, 218B, 91ms]
  Pass  status is 401

Sub-folder Get the user
  GET http://127.0.0.1:5000/users/9 [200 OK, 335B, 12ms]
  Pass  status is 200

Folder 2. Categories
Sub-folder Create a category
  POST http://127.0.0.1:5000/categories [201 CREATED, 305B, 25ms]
  Pass  status is 201

Sub-folder List categories
  GET http://127.0.0.1:5000/categories [200 OK, 1.23kB, 11ms]
  Pass  status is 200
  Pass  it is a list

Sub-folder Update the category
  PUT http://127.0.0.1:5000/categories/7 [200 OK, 307B, 19ms]
  Pass  status is 200
  Pass  description changed

Folder 3. Products
Sub-folder Create a product
  POST http://127.0.0.1:5000/products [201 CREATED, 396B, 17ms]
  Pass  status is 201
  Pass  price is saved

Sub-folder Create a product with a negative price
  POST http://127.0.0.1:5000/products [422 UNPROCESSABLE ENTITY, 225B, 10ms]
  Pass  status is 422

Sub-folder List products
  GET http://127.0.0.1:5000/products [200 OK, 5.58kB, 14ms]
  Pass  status is 200
  Pass  it is a list

Sub-folder Get the product
  GET http://127.0.0.1:5000/products/23 [200 OK, 391B, 14ms]
  Pass  status is 200

Sub-folder Update the product
  PUT http://127.0.0.1:5000/products/23 [200 OK, 391B, 25ms]
  Pass  status is 200
  Pass  price and stock changed

Sub-folder Get the category with its products
  GET http://127.0.0.1:5000/categories/7 [200 OK, 593B, 14ms]
  Pass  status is 200
  Pass  the product is listed

Folder 4. Orders
Sub-folder Place an order
  POST http://127.0.0.1:5000/orders [201 CREATED, 573B, 37ms]
  Pass  status is 201
  Pass  total is calculated by the server

Sub-folder List my orders
  GET http://127.0.0.1:5000/orders?user_id=9 [200 OK, 612B, 22ms]
  Pass  status is 200
  Pass  one order

Sub-folder Get the order with its items
  GET http://127.0.0.1:5000/orders/15 [200 OK, 568B, 12ms]
  Pass  status is 200
  Pass  product details are included

Sub-folder Update the order
  PUT http://127.0.0.1:5000/orders/15 [200 OK, 565B, 27ms]
  Pass  status is 200
  Pass  order is paid with 3 units

Sub-folder Delete a product that has an active order
  DELETE http://127.0.0.1:5000/products/23 [409 CONFLICT, 241B, 11ms]
  Pass  status is 409

Sub-folder Delete the order
  DELETE http://127.0.0.1:5000/orders/15 [200 OK, 201B, 22ms]
  Pass  status is 200

Folder 5. Delete
Sub-folder Delete the product
  DELETE http://127.0.0.1:5000/products/23 [200 OK, 203B, 15ms]
  Pass  status is 200

Sub-folder The product is gone
  GET http://127.0.0.1:5000/products/23 [404 NOT FOUND, 210B, 11ms]
  Pass  status is 404

Sub-folder Delete the category
  DELETE http://127.0.0.1:5000/categories/7 [200 OK, 203B, 23ms]
  Pass  status is 200
```

**Load simulation from 50 to 200 users:** see [the results](load-test.md).
