<div align="center">

<img src="docs/images/midad-logo.png" alt="Midad logo" width="420">

# Midad | مِدَادٌ

**An online bookstore and order processing system**

![Python](https://img.shields.io/badge/Python-3.10+-2b1a66)
![Flask](https://img.shields.io/badge/Flask-3.1-2b1a66)
![MySQL](https://img.shields.io/badge/MySQL-8.0-2b1a66)
![Docker](https://img.shields.io/badge/Docker-Compose-2b1a66)

</div>

---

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

| Name | ID |
|---|---|
| Andrew Sameh | 9489 |
| Galal Tamman | 9453 |
| Mazen Elkashlan | 9445 |
| Mohamed Hassan | 9646 |

## Contents

- [About](#about)
- [Features](#features)
- [Screenshots](#screenshots)
- [Tech stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Getting started](#getting-started)
- [Test accounts](#test-accounts)
- [Database](#database)
- [Pages](#pages)
- [Project structure](#project-structure)
- [Settings](#settings)
- [Common problems](#common-problems)
- [Credits](#credits)

## About

Midad is a bookstore with two kinds of users. **Customers** search for books, fill a cart and
check out. **Admins** manage the books and stock, order from publishers and read sales reports.

![Home page](docs/images/home.png)

## Features

**Customers**
- Sign up, log in, and edit their details and password
- Search by title, ISBN, author, publisher or category
- Add, update and remove books in the cart, limited by the stock
- Check out with a checked card number and expiry date
- See past orders with the price paid at the time

**Admins**
- Add books with one or more authors, and edit their details and stock
- See the number of books and customers, and the total sales
- Reports: sales between two dates, top 5 customers in the last 3 months, top 3 books in a category

**In progress**
- Publisher orders: created when stock drops below the threshold, and added to the stock when confirmed
- Reports: times a book was ordered, pending publisher orders

## Screenshots

| Books and search | One book |
|---|---|
| ![Books page](docs/images/books.png) | ![Book page](docs/images/book.png) |

| Cart | Checkout |
|---|---|
| ![Cart page](docs/images/cart.png) | ![Checkout page](docs/images/checkout.png) |

| Admin dashboard | Sales report |
|---|---|
| ![Admin dashboard](docs/images/dashboard.png) | ![Sales report](docs/images/sales-report.png) |

*The screenshots use sample data.*

## Tech stack

| Part | Technology |
|---|---|
| Language | Python 3.10+ |
| Web framework | Flask 3.1 |
| Database | MySQL 8.0, running in Docker |
| Database access | SQLAlchemy 2.1 and PyMySQL, with hand-written SQL for the cart, checkout and reports |
| Login | Flask-Login, with passwords stored as PBKDF2 hashes |
| Pages | Jinja2 templates, plain CSS and JavaScript |

## Prerequisites

| Tool | Version | Check it with |
|---|---|---|
| Python | 3.10 or newer | `python3 --version` |
| pip and venv | Come with Python | `pip --version` |
| Docker | Any recent version | `docker --version` |
| Docker Compose | v2 | `docker compose version` |
| Git | Any recent version | `git --version` |

On Ubuntu, install the Python tools and Git with:

```bash
sudo apt install -y python3 python3-venv python3-pip git
```

## Getting started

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

## Test accounts

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Customer | Create one from **Sign up** | |

To place an order, use this fake card. No money is charged, and card details are never saved.

| Card number | Expiry | CVV |
|---|---|---|
| `4242 4242 4242 4242` | `12/30` | `123` |

## Database

| Table | What it holds |
|---|---|
| `users` | Customers and admins |
| `publishers` | Publisher names, addresses and phone numbers |
| `authors` | Author names |
| `books` | Book details, price, stock and threshold |
| `book_authors` | Which authors wrote which book |
| `cart_items` | Books in each customer's cart |
| `customer_orders` | One row for each completed order |
| `order_items` | The books in each order, with the price paid |

- **Checkout is one transaction.** The order is saved, the stock goes down and the cart is emptied
  together, or nothing changes. The books are locked with `SELECT ... FOR UPDATE`, so two customers
  can't buy the same last copy.
- **Old orders keep their price.** `order_items.unit_price` stores what the customer paid, so
  changing a book's price doesn't change past orders.
- **Rules live in the database too.** Primary keys, foreign keys and `CHECK` constraints reject bad data.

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

## Project structure

```text
order-processing/
├── main.py                 # starts the site
├── config.py               # settings
├── requirements.txt        # Python packages
├── docker-compose.yml      # MySQL container
├── db/
│   ├── schema.sql          # tables
│   ├── triggers.sql        # triggers
│   └── seed_data.sql       # sample data
├── docs/
│   ├── erd/                # ER diagram
│   └── images/             # README pictures
└── app/
    ├── models.py           # user and book classes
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
| `SECRET_KEY` | A development key. Change it before putting the site online |

## Common problems

| Problem | Fix |
|---|---|
| `Can't connect to MySQL server` | Run `docker compose up -d` and wait 30 seconds |
| Port `3306` is already in use | Stop the MySQL that is already running on your computer |
| `Table ... doesn't exist` | Rebuild the database with the two commands above |
| `ModuleNotFoundError` | Run `source venv/bin/activate`, then install the packages again |
| The page looks old after an update | Press `Ctrl+Shift+R` |

## Credits

- **Logo:** drawn for this project. The name is set in [Tashkeel Kitab](https://github.com/ieasybooks/tashkeel-kitab).
- **Fonts:** Archivo Black, Cardo and DM Sans, saved in `app/static/fonts` so the site works offline.

All fonts are free to use under the SIL Open Font License.

## Working on the project

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. Work on your own branch, and open a pull request to `main`.

---

<div align="center">

Made for the Database Systems course at Alexandria University, for academic use only.

</div>
