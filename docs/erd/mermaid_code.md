# Mermaid ER Diagram Code

## Website

Go to [mermaid.live](https://mermaid.live/) to render the diagram using the code.

You can use AI to extend the code from the SQL schema.

## Code

```mermaid
erDiagram
    USERS {
        INT id PK
        VARCHAR username UK
        VARCHAR password_hash
        VARCHAR first_name
        VARCHAR last_name
        VARCHAR email UK
        VARCHAR phone
        VARCHAR shipping_address
        VARCHAR role
        DATETIME created_at
        DATETIME updated_at
    }

    PUBLISHERS {
        INT publisher_id PK
        VARCHAR name UK
        VARCHAR address
        VARCHAR phone
    }

    AUTHORS {
        INT author_id PK
        VARCHAR first_name
        VARCHAR last_name
    }

    BOOKS {
        VARCHAR isbn PK
        VARCHAR title
        INT publisher_id FK
        SMALLINT publication_year
        DECIMAL price
        VARCHAR category
        INT quantity_in_stock
        INT threshold
    }

    BOOK_AUTHORS {
        VARCHAR book_isbn PK,FK
        INT author_id PK,FK
    }

    CART_ITEMS {
        INT user_id PK,FK
        VARCHAR isbn PK,FK
        INT quantity
    }

    PUBLISHER_ORDERS {
        INT order_id PK
        VARCHAR isbn FK
        INT order_quantity
        DATETIME order_date
        VARCHAR status
        DATETIME confirmed_date
    }

    CUSTOMER_ORDERS {
        INT id PK
        INT user_id FK
        DATETIME order_date
        DECIMAL total_price
    }

    ORDER_ITEMS {
        INT order_id PK,FK
        VARCHAR isbn PK,FK
        INT quantity
        DECIMAL unit_price
    }

    PUBLISHERS ||--o{ BOOKS : "publishes"
    BOOKS ||--o{ BOOK_AUTHORS : "has"
    AUTHORS ||--o{ BOOK_AUTHORS : "writes"
    USERS ||--o{ CART_ITEMS : "holds"
    BOOKS ||--o{ CART_ITEMS : "in_cart"
    BOOKS ||--o{ PUBLISHER_ORDERS : "restocked_by"
    USERS ||--o{ CUSTOMER_ORDERS : "places"
    CUSTOMER_ORDERS ||--o{ ORDER_ITEMS : "contains"
    BOOKS ||--o{ ORDER_ITEMS : "included_in"
```
