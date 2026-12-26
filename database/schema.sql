-- RevoShop database schema (PostgreSQL)
--
-- Run this once against an empty database named revoshop_db.
-- Tables are created parents first, so every foreign key has a target.
--
-- Conventions
--   * Tables are plural snake_case; every entity table has a primary key "id".
--   * Foreign keys are named <singular_table>_id.
--   * Constraints are named, so an error message says which rule was broken.

BEGIN;

-- Account records. There is deliberately no "role" column yet:
-- Checkpoint 2 adds it through a migration.
CREATE TABLE users (
    id            SERIAL,
    username      VARCHAR(50)  NOT NULL,
    email         VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW(),

    CONSTRAINT pk_users PRIMARY KEY (id),
    CONSTRAINT uq_users_username UNIQUE (username),
    CONSTRAINT uq_users_email UNIQUE (email)
);

CREATE TABLE categories (
    id          SERIAL,
    name        VARCHAR(100) NOT NULL,
    description TEXT,
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),

    CONSTRAINT pk_categories PRIMARY KEY (id),
    CONSTRAINT uq_categories_name UNIQUE (name)
);

-- One category has many products. A category that still has products
-- cannot be deleted (RESTRICT), so no product silently loses its category.
CREATE TABLE products (
    id          SERIAL,
    category_id INTEGER        NOT NULL,
    name        VARCHAR(150)   NOT NULL,
    description TEXT,
    price       NUMERIC(12, 2) NOT NULL,
    stock       INTEGER        NOT NULL DEFAULT 0,
    is_active   BOOLEAN        NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ    NOT NULL DEFAULT NOW(),

    CONSTRAINT pk_products PRIMARY KEY (id),
    CONSTRAINT fk_products_category_id_categories
        FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE RESTRICT,
    CONSTRAINT ck_products_price_non_negative CHECK (price >= 0),
    CONSTRAINT ck_products_stock_non_negative CHECK (stock >= 0)
);

-- PostgreSQL does not index foreign keys by itself.
CREATE INDEX ix_products_category_id ON products (category_id);

-- One user places many orders. Orders are business history, so a user
-- who has orders cannot be deleted.
CREATE TABLE orders (
    id         SERIAL,
    user_id    INTEGER     NOT NULL,
    status     VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT pk_orders PRIMARY KEY (id),
    CONSTRAINT fk_orders_user_id_users
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE RESTRICT,
    CONSTRAINT ck_orders_status_allowed
        CHECK (status IN ('pending', 'paid', 'shipped', 'completed', 'cancelled'))
);

CREATE INDEX ix_orders_user_id ON orders (user_id);

-- Junction table: one order has many products, one product is in many orders.
-- The composite primary key stops the same product appearing twice in an order.
-- unit_price is a snapshot, so a later price change does not rewrite history.
CREATE TABLE order_items (
    order_id   INTEGER        NOT NULL,
    product_id INTEGER        NOT NULL,
    quantity   INTEGER        NOT NULL DEFAULT 1,
    unit_price NUMERIC(12, 2) NOT NULL,

    CONSTRAINT pk_order_items PRIMARY KEY (order_id, product_id),
    CONSTRAINT fk_order_items_order_id_orders
        FOREIGN KEY (order_id) REFERENCES orders (id) ON DELETE CASCADE,
    CONSTRAINT fk_order_items_product_id_products
        FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE RESTRICT,
    CONSTRAINT ck_order_items_quantity_positive CHECK (quantity > 0),
    CONSTRAINT ck_order_items_unit_price_non_negative CHECK (unit_price >= 0)
);

-- The primary key already covers lookups by order_id.
CREATE INDEX ix_order_items_product_id ON order_items (product_id);

COMMIT;
