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

COMMIT;
