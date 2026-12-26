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

COMMIT;
