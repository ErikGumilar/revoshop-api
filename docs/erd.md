# Entity relationship diagram

```mermaid
erDiagram
    users ||--o{ orders : places
    categories ||--o{ products : contains
    orders ||--|{ order_items : has
    products ||--o{ order_items : "appears in"

    users {
        serial id PK
        varchar(50) username UK
        varchar(255) email UK
        varchar(255) password_hash
        varchar(20) role
        timestamptz created_at
    }
    categories {
        serial id PK
        varchar(100) name UK
        text description
        timestamptz created_at
    }
    products {
        serial id PK
        integer category_id FK
        varchar(150) name
        text description
        numeric(12-2) price
        integer stock
        boolean is_active
        timestamptz created_at
    }
    orders {
        serial id PK
        integer user_id FK
        varchar(20) status
        timestamptz created_at
    }
    order_items {
        integer order_id PK, FK
        integer product_id PK, FK
        integer quantity
        numeric(12-2) unit_price
    }
```

The same diagram from the pgAdmin ERD tool, made in checkpoint 1 before `users.role` was added:

![ERD in pgAdmin](screenshots/checkpoint-1/03-erd-pgadmin.jpg)

## Relationships

| Parent | Child | Type | When the parent is deleted |
|---|---|---|---|
| `users` | `orders` | one to many | Rejected while the user has orders |
| `categories` | `products` | one to many | Rejected while the category has products |
| `orders` | `order_items` | one to many | The items are deleted with the order |
| `products` | `order_items` | one to many | Rejected while an order still refers to the product |

`order_items` turns the many-to-many relationship between orders and products into two one-to-many relationships.

## Design decisions

- **Money is `NUMERIC(12, 2)`**, never a floating-point type, so totals are exact.
- **`order_items.unit_price` is a snapshot** of the price at the time of purchase.
- **Order totals are calculated**, not stored, so they cannot disagree with the items.
- **`products.is_active`** hides a product from the shop while past orders can still show it.
- **Times are `TIMESTAMPTZ`**, so they stay correct across time zones.
