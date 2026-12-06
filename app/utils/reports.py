"""Report query functions (raw SQL, returns row dicts).

These functions are placeholders — implementation with actual SQL
queries will be done by Team Member 3.
"""


def get_sales_by_date_range(start_date, end_date):
    """Get total sales by date range.

    Args:
        start_date: Start date string.
        end_date: End date string.

    Returns:
        List of dicts with sale data.
    """
    # TODO: Implement raw SQL query
    return []


def get_top_customers(limit=5):
    """Get top N customers by total spending.

    Args:
        limit: Number of customers to return.

    Returns:
        List of dicts with customer spending data.
    """
    # TODO: Implement raw SQL query
    return []


def get_top_books_by_category(limit=3):
    """Get top N books per category by sales.

    Args:
        limit: Number of books per category.

    Returns:
        List of dicts with book sales data.
    """
    # TODO: Implement raw SQL query
    return []


def get_book_order_frequency(isbn):
    """Get order frequency for a specific book.

    Args:
        isbn: Book ISBN.

    Returns:
        List of dicts with order frequency data.
    """
    # TODO: Implement raw SQL query
    return []


def get_pending_publisher_orders():
    """Get unconfirmed publisher orders.

    Returns:
        List of dicts with pending order data.
    """
    # TODO: Implement raw SQL query
    return []
