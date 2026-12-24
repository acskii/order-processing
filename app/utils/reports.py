"""SQL queries for the admin dashboard and reports."""

from datetime import timedelta

from sqlalchemy import text

from app import db


def get_dashboard_stats():
    """Return the numbers at the top of the dashboard."""
    return db.execute(text("""
        SELECT (SELECT COUNT(*) FROM books) AS books,
               (SELECT COALESCE(SUM(total_price), 0) FROM customer_orders) AS sales,
               (SELECT COUNT(*) FROM users WHERE role = 'Customer') AS customers
    """)).mappings().first()


def get_sales_by_date_range(start_date, end_date):
    """Return the totals, and the sales of each book, between two dates."""
    # stop at the start of the next day, so the end date is included
    dates = {'start': start_date, 'stop': end_date + timedelta(days=1)}

    summary = db.execute(text("""
        SELECT COUNT(DISTINCT o.id) AS orders,
               COALESCE(SUM(i.quantity), 0) AS books_sold,
               COALESCE(SUM(i.quantity * i.unit_price), 0) AS total
        FROM customer_orders o
        JOIN order_items i ON o.id = i.order_id
        WHERE o.order_date >= :start AND o.order_date < :stop
    """), dates).mappings().first()

    books = db.execute(text("""
        SELECT b.isbn, b.title,
               SUM(i.quantity) AS books_sold,
               SUM(i.quantity * i.unit_price) AS total
        FROM customer_orders o
        JOIN order_items i ON o.id = i.order_id
        JOIN books b ON i.isbn = b.isbn
        WHERE o.order_date >= :start AND o.order_date < :stop
        GROUP BY b.isbn, b.title
        ORDER BY books_sold DESC, b.title
    """), dates).mappings().all()

    return summary, books


def get_top_customers(limit=5):
    """Return the customers who spent the most in the last 3 months."""
    return db.execute(text("""
        SELECT u.username, u.first_name, u.last_name, u.email,
               COUNT(o.id) AS orders,
               SUM(o.total_price) AS total
        FROM customer_orders o
        JOIN users u ON o.user_id = u.id
        WHERE o.order_date >= DATE_SUB(NOW(), INTERVAL 3 MONTH)
        GROUP BY u.id, u.username, u.first_name, u.last_name, u.email
        ORDER BY total DESC, u.username
        LIMIT :limit
    """), {'limit': limit}).mappings().all()


def get_top_books_by_category(category, limit=3):
    """Return the best-selling books in one category."""
    return db.execute(text("""
        SELECT b.isbn, b.title, SUM(i.quantity) AS books_sold
        FROM order_items i
        JOIN books b ON i.isbn = b.isbn
        WHERE b.category = :category
        GROUP BY b.isbn, b.title
        ORDER BY books_sold DESC, b.title
        LIMIT :limit
    """), {'category': category, 'limit': limit}).mappings().all()
