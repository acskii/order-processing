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

-- Publishers
CREATE TABLE IF NOT EXISTS publishers (
    publisher_id         INT              AUTO_INCREMENT PRIMARY KEY,
    name                 VARCHAR(100)     NOT NULL UNIQUE,
    address              VARCHAR(255)     NOT NULL,
    phone                VARCHAR(25)      NOT NULL
);

-- Authors
CREATE TABLE IF NOT EXISTS authors (
    author_id            INT              AUTO_INCREMENT PRIMARY KEY,
    first_name           VARCHAR(50)      NOT NULL,
    last_name            VARCHAR(50)      NOT NULL
);

-- Books
CREATE TABLE IF NOT EXISTS books (
    isbn                 VARCHAR(13)      PRIMARY KEY,
    title                VARCHAR(200)     NOT NULL,
    publisher_id         INT              NOT NULL,
    publication_year     SMALLINT         NOT NULL,
    price                DECIMAL(8, 2)    NOT NULL,
    category             VARCHAR(20)      NOT NULL CHECK (category IN ('Science', 'Art', 'Religion', 'History', 'Geography')),
    quantity_in_stock    INT              NOT NULL DEFAULT 0,
    threshold            INT              NOT NULL DEFAULT 5,
    CONSTRAINT fk_books_publisher
        FOREIGN KEY (publisher_id) REFERENCES publishers(publisher_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

-- Book_Author junction table (many-to-many)
CREATE TABLE IF NOT EXISTS book_authors (
    book_isbn            VARCHAR(13)      NOT NULL,
    author_id            INT              NOT NULL,
    PRIMARY KEY (book_isbn, author_id),
    CONSTRAINT fk_ba_book
        FOREIGN KEY (book_isbn) REFERENCES books(isbn)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_ba_author
        FOREIGN KEY (author_id) REFERENCES authors(author_id)
        ON UPDATE CASCADE ON DELETE CASCADE
);

-- Cart items
CREATE TABLE IF NOT EXISTS cart_items (
    user_id     INT          NOT NULL,
    isbn        VARCHAR(13)  NOT NULL,
    quantity    INT          NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (user_id, isbn),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (isbn) REFERENCES books(isbn) ON UPDATE CASCADE ON DELETE CASCADE
);

-- Customer orders: one row per completed order
CREATE TABLE IF NOT EXISTS customer_orders (
    id              INT             AUTO_INCREMENT PRIMARY KEY,
    user_id         INT             NOT NULL,
    order_date      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_price     DECIMAL(10,2)   NOT NULL CHECK (total_price > 0),
    FOREIGN KEY     (user_id)       REFERENCES users(id) 
);

-- Order items: the books inside each order
CREATE TABLE IF NOT EXISTS order_items (
    order_id        INT             NOT NULL,
    isbn            VARCHAR(13)     NOT NULL,
    quantity        INT             NOT NULL CHECK (quantity > 0),
    unit_price      DECIMAL(8,2)    NOT NULL CHECK (unit_price > 0),
    PRIMARY KEY                     (order_id , isbn),
    FOREIGN KEY     (order_id)      REFERENCES customer_orders(id),
    FOREIGN KEY     (isbn)          REFERENCES books(isbn)       
);

-- publisher_orders
CREATE TABLE IF NOT EXISTS publisher_orders (
    id              INT              AUTO_INCREMENT PRIMARY KEY,
    isbn            VARCHAR(13)     NOT NULL,
    quantity        INT             NOT NULL CHECK (quantity > 0),
    order_date      DATETIME         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `status`        VARCHAR(20)      NOT NULL DEFAULT 'pending' CHECK (`status` IN ('pending', 'confirmed')),
    CONSTRAINT fk_book_isbn
        FOREIGN KEY (isbn) REFERENCES books(isbn)
        ON UPDATE CASCADE ON DELETE RESTRICT       
);