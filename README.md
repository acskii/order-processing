<div align="center">

<img src="docs/images/midad-logo.png" alt="Midad logo" width="420">

# Midad | مِدَادٌ

</div>

## Course

| | |
|---|---|
| **Course** | Database Systems |
| **Course code** | CC471 |
| **Semester** | Fall 2026 |
| **Instructor** | Prof. Dr. Yousry Taha |
| **Program** | Computer and Communications, Specialized Scientific Programs |
| **Faculty** | Faculty of Engineering |
| **University** | Alexandria University |

## Team

| Name | ID | Responsibilities |
|---|---|---|
| Andrew Sameh | 9489 | Core Structure & Authentication & Search |
| Galal Tamman | 9453 | Publisher Orders & Low Stock Trigger |
| Mazen Elkashlan | 9445 | Cart & Checkout & Admin Panel & Reports & UI Re-design |
| Mohamed Hassan | 9646 | Makefile, TestCases, PreventNeg Triggers & Final Report |

## Table of Contents

- [About](#about)
- [Features](#features)
- [Getting started](#getting-started)
- [Tech stack](#tech-stack)
- [Test Credentials](#test-credentials)
- [Database](#database)
- [Pages](#pages)
- [Project structure](#project-structure)
- [Settings](#settings)
- [Credits](#credits)

## About

Midad is a bookstore with two kinds of users. **Customers** search for books, fill a cart and
check out. **Admins** manage the books and stock, order from publishers and read sales reports.

## Features

### Customers

- Sign up, log in, and edit their details and password
- Search by title, ISBN, author, publisher or category
- Add, update and remove books in the cart, limited by the stock
- Check out with a checked card number and expiry date
- See past orders with the price paid at the time

### Admins

- Add books with one or more authors, and edit their details and stock
- See the number of books, customers and pending orders, and the total sales
- Order from publishers: an order is created when a book's stock drops below its threshold, and the
  copies are added to the stock when the order is confirmed
- Reports: sales between two dates, top 5 customers in the last 3 months, top 3 books in a category,
  times a book was ordered, and pending publisher orders

## Tech stack

| Part | Technology |
|---|---|
| Language | Python 3.10+ |
| Web framework | Flask 3.1 |
| Database | MySQL 8.0, running in Docker |
| Database access | SQLAlchemy 2.1 ORM and PyMySQL |
| Login | Flask-Login, with passwords stored as PBKDF2 hashes |
| Pages | Jinja2 templates, plain CSS and JavaScript |

## Getting started

### Prerequisites

- Python 3.10+
- Pip
- Docker
- Docker Compose

**1. Get the project**

```bash
git clone https://github.com/acskii/order-processing.git
cd order-processing
```

**2. Install the packages**

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**3. Start the database**

```bash
docker compose up -d
```

Wait about 30 seconds the first time, while MySQL creates the tables and sample books.

**4. Run the site**

```bash
python main.py
```

Open <http://localhost:5000>.

## Test Credentials

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |

To place an order, use this fake card. No money is charged, and card details are never saved.

| Card number | Expiry | CVV |
|---|---|---|
| `4242 4242 4242 4242` | `12/30` | `123` |

## Database

The ER diagram is in [`docs/erd`](docs/erd).

**After changing any file in `db/`, rebuild the database.** This deletes all local data:

```bash
docker compose down -v
docker compose up -d
```

**To open MySQL:**

```bash
docker exec -it bookstore-db mysql -ubookstore -pbookstore bookstore
```

## Pages

| Page | Address | Who can open it |
|---|---|---|
| Home | `/` | Everyone |
| Books and search | `/search` | Everyone |
| One book | `/book/<isbn>` | Everyone |
| Log in, sign up | `/login`, `/signup` | Everyone |
| Profile | `/profile` | Logged-in users |
| Cart | `/cart` | Customers |
| Checkout | `/checkout` | Customers |
| My orders | `/orders` | Customers |
| Dashboard | `/admin/` | Admins |
| Manage books | `/admin/books` | Admins |
| Add a book | `/admin/books/add` | Admins |
| Edit a book | `/admin/books/<isbn>/edit` | Admins |
| Publisher orders | `/admin/orders` | Admins |
| Sales report | `/admin/report/sales` | Admins |
| Top customers | `/admin/report/top-customers` | Admins |
| Top books | `/admin/report/top-books` | Admins |
| Times a book was ordered | `/admin/report/book-orders` | Admins |
| Pending publisher orders | `/admin/report/pending-orders` | Admins |

## Project Structure

```text
order-processing/
├── main.py                 # starts the site
├── config.py               # settings
├── requirements.txt        # Python packages
├── docker-compose.yml      # MySQL container
├── Makefile                # rebuilds the database and tests the triggers
├── db/
│   ├── schema.sql          # tables
│   ├── triggers.sql        # LOW_STOCK and PREVENT_NEGATIVE_STOCK
│   └── seed_data.sql       # sample data
├── test/
│   └── test_triggers.sql   # trigger tests
├── docs/
│   ├── erd/                # ER diagram
│   └── images/             # logo
└── app/
    ├── models.py           # one class for each table
    ├── db_connector.py     # database connection
    ├── routes/             # auth, shared, customer and admin pages
    ├── utils/              # card checks and report queries
    ├── templates/          # HTML pages
    └── static/             # CSS, JavaScript, fonts and logo
```

## Settings

The defaults work without any setup. To change them, set these environment variables:

| Variable | Default |
|---|---|
| `DATABASE_URL` | `mysql+pymysql://bookstore:bookstore@localhost:3306/bookstore` |

## Credits

- **Logo:** drawn for this project. The name is set in [Tashkeel Kitab](https://github.com/ieasybooks/tashkeel-kitab).
- **Fonts:** Archivo Black, Cardo and DM Sans, saved in `app/static/fonts` so the site works offline.

All fonts are free to use under the SIL Open Font License.

## Working on the project

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Work on your own branch, and open a pull request to `main`.

---

Made for the Database Systems course at Alexandria University, for academic use only.
