# Online Bookstore — Database Project

An online bookstore management system supporting Administrators and Customers. Built as a Flask web application with a relational database backend (SQLite by default, PostgreSQL via Docker).

## Project Overview

This system manages books, publishers, stock levels, orders, sales transactions, shopping carts, and user accounts. It enforces data integrity through database constraints and triggers.

### Features

- **Admin capabilities:**
  - Add, modify, and search books
  - Manage publisher replenishment orders (place, confirm)
  - Generate reports (sales totals, top customers, top books, order counts, pending orders)
  - All stock integrity enforced by database triggers

- **Customer capabilities:**
  - Register and manage accounts
  - Search books by any attribute
  - Manage shopping cart (add, view, remove items)
  - Checkout with credit card validation (Luhn algorithm)
  - View order history

- **Shared features:**
  - Search books by ISBN, title, category, author, or publisher
  - View individual book details and availability

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Web framework | Flask (Python) |
| Database ORM | SQLAlchemy |
| Authentication | Flask-Login (session-based) |
| Database engine | MySQL (via Docker) |
| Template engine | Jinja2 |
| Styling | Custom CSS with CSS variables |

## Quick Start

### Prerequisites

- Python 3.10+
- Pip
- Docker
- Docker Compose

### Setup

1. Clone the repository

  ```bash
    git clone https://github.com/acskii/order-processing
    cd order-processing
  ```

2. Create and activate a virtual environment

  ```bash
    python3 -m venv venv
    source venv/bin/activate   # On Windows: venv\Scripts\activate
  ```

3. Install dependencies

  ```bash
    pip install -r requirements.txt
  ```

4. Start MySQL via Docker

  ```bash
    docker compose up -d
  ```

5. Run the application

  ```bash
    python main.py
  ```

The application will be available at `http://localhost:5000`.

## Project Structure

```
/
├── main.py                   # Application main
├── config.py                 # Application configuration
├── requirements.txt          # Python dependencies
├── docker-compose.yml        # PostgreSQL container
├── README.md                 # This file
├── CONTRIBUTING.md           # Contribution guide
├── docs/                     # Manual reports, ERD diagrams
│   ├── erd/                  # ERD diagram files
│   └── relational-schema.md  # Relational schema documentation
├── db/                       # Database SQL files
│   ├── schema.sql            # Table definitions
│   ├── triggers.sql          # Database triggers
│   └── seed_data.sql         # Sample data
├── app/                      # Application source code
│   ├── __init__.py           # App factory
│   ├── db_connector.py       # Database connection
│   ├── models.py             # ORM models
│   ├── routes/               # Route blueprints
│   ├── templates/            # HTML templates
│   └── utils/                # Shared utilities
└── static/                   # CSS, JS, images (static files)
```

## Team Roles

| Member | Responsibility |
|--------|---------------|
| ? | Database schema, triggers, seed data, ERD |
| ? | Application core, authentication, search, shared utilities |
| ? | Admin routes, book management, publisher orders, reports |
| ? | Customer routes, shopping cart, checkout, order history, profile |

## License

This project is for academic purposes.
