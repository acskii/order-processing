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
| Database engine | SQLite (default), PostgreSQL (via Docker) |
| Template engine | Jinja2 |
| Styling | Custom CSS with CSS variables |

## Quick Start

### Prerequisites

- Python 3.10+
- Pip
- (Optional) Docker + Docker Compose for PostgreSQL

### Setup

```bash
# 1. Clone the repository
git clone <repo-url>
cd bookstore

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Start PostgreSQL via Docker
docker compose up -d

# 5. (Optional) Set DATABASE_URL for PostgreSQL
export DATABASE_URL="postgresql://bookstore:bookstore@localhost:5432/bookstore"

# 6. Initialize the database
# This runs schema.sql and seed_data.sql against the configured database
python init_db.py

# 7. Run the application
python run.py
```

The application will be available at `http://localhost:5000`.

### Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Customer | alice_customer | alice123 |
| Customer | bob_shopper | bob123 |
| Customer | carol_reader | carol123 |

> **Note:** Default passwords are set during initialization. Change them in production.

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
│   ├── extensions.py         # Extension instances
│   ├── models.py             # ORM models
│   ├── routes/               # Route blueprints
│   ├── templates/            # HTML templates
│   └── utils/                # Shared utilities
└── static/                   # CSS, JS, images
```

## Team Roles

| Member | Responsibility |
|--------|---------------|
| Member 1 | Database schema, triggers, seed data, ERD |
| Member 2 | Application core, authentication, search, shared utilities |
| Member 3 | Admin routes, book management, publisher orders, reports |
| Member 4 | Customer routes, shopping cart, checkout, order history, profile |

## Running with SQLite (Default)

No configuration needed. The app connects to `bookstore.db` in the project root on first run.

## Running with PostgreSQL (Docker)

```bash
# 1. Start the database container
docker compose up -d

# 2. Set the connection string
export DATABASE_URL="postgresql://bookstore:bookstore@localhost:5432/bookstore"

# 3. Initialize the database
python init_db.py

# 4. Run the app
python run.py
```

## License

This project is for academic purposes.
