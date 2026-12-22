-- =============================================================
-- Bookstore Database Schema
-- =============================================================

-- Users
CREATE TABLE IF NOT EXISTS users (
    id                   INT              AUTO_INCREMENT PRIMARY KEY,
    username             VARCHAR(50)      NOT NULL UNIQUE,
    password_hash        VARCHAR(255)     NOT NULL,
    first_name           VARCHAR(50)      NOT NULL,
    last_name            VARCHAR(50)      NOT NULL,
    email                VARCHAR(120)     NOT NULL UNIQUE,
    phone                VARCHAR(25)      NOT NULL,
    shipping_address     VARCHAR(255)     NULL,
    role                 VARCHAR(10)      NOT NULL CHECK (role IN ('Admin', 'Customer')),
    created_at           DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at           DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
