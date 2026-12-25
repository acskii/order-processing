"""SQL queries for the admin dashboard and reports."""

from datetime import timedelta, datetime

from sqlalchemy import select, func, and_

from app import db
from app.models import Book, CustomerOrder, OrderItem, PublisherOrder, User


def get_dashboard_stats():
    """Return the numbers at the top of the dashboard."""
    books_count = db.scalar(select(func.count()).select_from(Book))
    sales = db.scalar(
        select(func.coalesce(func.sum(CustomerOrder.total_price), 0))
        .select_from(CustomerOrder)
    )
    customers_count = db.scalar(
        select(func.count()).where(User.role == 'Customer')
    )
    pending_count = db.scalar(
        select(func.count()).where(PublisherOrder.status == 'pending')
    )
    return {
        'books': books_count,
        'sales': float(sales),
        'customers': customers_count,
        'pending': pending_count,
    }


def get_sales_by_date_range(start_date, end_date):
    """Return the totals, and the sales of each book, between two dates."""
    # stop at the start of the next day, so the end date is included
    stop = end_date + timedelta(days=1)
    date_filter = and_(
        CustomerOrder.order_date >= start_date,
        CustomerOrder.order_date < stop,
    )

    summary = db.execute(
        select(
            func.count(CustomerOrder.id.distinct()).label('orders'),
            func.coalesce(func.sum(OrderItem.quantity), 0).label('books_sold'),
            func.coalesce(func.sum(OrderItem.quantity * OrderItem.unit_price), 0).label('total'),
        )
        .select_from(CustomerOrder)
        .join(OrderItem, CustomerOrder.id == OrderItem.order_id)
        .where(date_filter)
    ).mappings().first()

    books = db.execute(
        select(
            Book.isbn,
            Book.title,
            func.sum(OrderItem.quantity).label('books_sold'),
            func.sum(OrderItem.quantity * OrderItem.unit_price).label('total'),
        )
        .join(OrderItem, Book.isbn == OrderItem.isbn)
        .join(CustomerOrder, OrderItem.order_id == CustomerOrder.id)
        .where(date_filter)
        .group_by(Book.isbn, Book.title)
        .order_by(func.sum(OrderItem.quantity).desc(), Book.title)
    ).all()

    books_list = [
        {'isbn': b[0], 'title': b[1], 'books_sold': int(b[2]), 'total': float(b[3])}
        for b in books
    ]

    return summary, books_list


def get_top_customers(limit=5):
    """Return the customers who spent the most in the last 3 months."""
    three_months_ago = datetime.now() - timedelta(days=90)
    rows = db.execute(
        select(
            User.username,
            User.first_name,
            User.last_name,
            User.email,
            func.count(CustomerOrder.id).label('orders'),
            func.sum(CustomerOrder.total_price).label('total'),
        )
        .join(CustomerOrder, User.id == CustomerOrder.user_id)
        .where(CustomerOrder.order_date >= three_months_ago)
        .group_by(User.id, User.username, User.first_name, User.last_name, User.email)
        .order_by(func.sum(CustomerOrder.total_price).desc(), User.username)
        .limit(limit)
    ).all()

    return [
        {
            'username': r[0],
            'first_name': r[1],
            'last_name': r[2],
            'email': r[3],
            'orders': r[4],
            'total': float(r[5]),
        }
        for r in rows
    ]


def get_top_books_by_category(category, limit=3):
    """Return the best-selling books in one category."""
    rows = db.execute(
        select(
            Book.isbn,
            Book.title,
            func.sum(OrderItem.quantity).label('books_sold'),
        )
        .join(OrderItem, Book.isbn == OrderItem.isbn)
        .where(Book.category == category)
        .group_by(Book.isbn, Book.title)
        .order_by(func.sum(OrderItem.quantity).desc(), Book.title)
        .limit(limit)
    ).all()

    return [
        {'isbn': r[0], 'title': r[1], 'books_sold': int(r[2])}
        for r in rows
    ]


def get_book_orders(isbn):
    """Return every publisher order placed for one book, newest first."""
    return db.scalars(
        select(PublisherOrder)
        .where(PublisherOrder.isbn == isbn)
        .order_by(PublisherOrder.order_date.desc(), PublisherOrder.id.desc())
    ).all()


def get_pending_orders():
    """Return the publisher orders that are not confirmed yet, oldest first."""
    rows = db.execute(
        select(PublisherOrder, Book.title)
        .join(Book, PublisherOrder.isbn == Book.isbn)
        .where(PublisherOrder.status == 'pending')
        .order_by(PublisherOrder.order_date, PublisherOrder.id)
    ).all()

    return [
        {
            'id': o.id,
            'isbn': o.isbn,
            'title': title,
            'quantity': o.quantity,
            'order_date': o.order_date,
        }
        for o, title in rows
    ]
