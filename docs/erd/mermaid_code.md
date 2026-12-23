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

    PUBLISHERS ||--o{ BOOKS : "publishes"
    BOOKS ||--o{ BOOK_AUTHORS : "has"
    AUTHORS ||--o{ BOOK_AUTHORS : "writes"
```
