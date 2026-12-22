# Online Bookstore — Database Project

An online bookstore management system supporting Administrators and Customers. Built as a Flask web application with a relational database backend (SQLite by default, PostgreSQL via Docker).

## Table of Content

- [Overview](#project-overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
  - [Setup](#setup)
  - [Defaults](#defaults)
- [Technologies](#tech-stack)
- [Routes](#current-routes)
- [File Structure](#project-structure)
- [Team](#team-roles)
- [License](#license)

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

### Defaults

There is one **admin** account already seeded from initialization to use.

**Credentials:**

| Username | Password |
|-----------|-----------|
| admin | admin123 |


## Tech Stack

| Component | Technology |
|-----------|-----------|
| Web framework | Flask (Python) |
| Database ORM | SQLAlchemy |
| Authentication | Flask-Login (session-based) |
| Database engine | MySQL (via Docker) |
| Template engine | Jinja2 |
| Styling | Custom CSS with CSS variables |

## Current Routes

These are **preset** routes that should help make the process easier, however this is by no means a way to enforce usage of routes in this structure only. Although, **discussion before changes** is required.

### Admin Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/admin/dashboard` | GET | Admin overview page |
| `/admin/books` | GET | List all books with stock levels |
| `/admin/books/add` | POST | Add new book with threshold |
| `/admin/books/<isbn>/edit` | GET/POST | Edit existing book |
| `/admin/orders` | GET | List publisher orders |
| `/admin/orders/<id>/confirm` | POST | Confirm order → updates stock via trigger |
| `/admin/reports/sales` | GET/POST | Sales report (date range filter) |
| `/admin/reports/top-customers` | GET | Top 5 customers (last 3 months) |
| `/admin/reports/top-books` | GET | Top 3 books by category |
| `/admin/reports/book-order-count` | GET | Order frequency for specific book |
| `/admin/reports/pending-orders` | GET | Unconfirmed publisher orders |

### Customer Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/cart` | GET | View cart contents with prices |
| `/cart/add` | POST | Add book to cart |
| `/cart/remove` | POST | Remove item from cart |
| `/checkout` | POST | Process cart with credit card validation |
| `/orders` | GET | View customer's past orders |
| `/profile` | GET/POST | Edit personal info and password |

### Auth Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/login` | GET/POST | Login form |
| `/signup` | GET/POST | New customer registration |
| `/logout` | POST | Logout |
| `/profile` | GET/POST | Edit profile (shared with customer routes) |

### Shared Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/search` | GET | Search books by ISBN, title, category, author, publisher |
| `/books/<isbn>` | GET | View individual book details |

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
│   └── erd/                  # ERD diagram files
├── db/                       # Database SQL files
│   ├── schema.sql            # Table definitions
│   ├── triggers.sql          # Database triggers
│   └── seed_data.sql         # Sample data
└── app/                      # Application source code
    ├── __init__.py           # App factory
    ├── db_connector.py       # Database connection
    ├── models.py             # ORM models
    ├── routes/               # Route blueprints
    ├── templates/            # HTML templates
    ├── utils/                # Shared utilities
    └── static/               # CSS, JS, images (static files)
```

## Team Roles

| Member | Responsibility |
|--------|---------------|
| ? | Database schema, triggers, seed data, ERD |
| Andrew Sameh | Application core, authentication, search, shared utilities |
| ? | Admin routes, book management, publisher orders, reports |
| ? | Customer routes, shopping cart, checkout, order history, profile |

## License

This project is for academic purposes.
