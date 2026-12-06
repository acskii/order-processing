"""Common helper functions: date format, currency format."""

from datetime import datetime


def format_date(date_value, fmt='%B %d, %Y'):
    """Format a date object or string for display.

    Args:
        date_value: datetime.date, datetime.datetime, or date string.
        fmt: Format string (default: 'Month DD, YYYY').

    Returns:
        Formatted date string, or empty string if input is None.
    """
    if date_value is None:
        return ''
    if isinstance(date_value, str):
        try:
            date_value = datetime.strptime(date_value, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            return str(date_value)
    return date_value.strftime(fmt)


def format_currency(amount):
    """Format a number as currency.

    Args:
        amount: Numeric amount.

    Returns:
        Formatted currency string (e.g., '$12.99').
    """
    if amount is None:
        return '$0.00'
    return f'${float(amount):.2f}'


def paginate(items, page=1, per_page=10):
    """Simple pagination helper.

    Args:
        items: List of items to paginate.
        page: Current page number (1-indexed).
        per_page: Items per page.

    Returns:
        Dict with 'items', 'page', 'per_page', 'total', 'pages'.
    """
    total = len(items)
    pages = max(1, (total + per_page - 1) // per_page)
    start = (page - 1) * per_page
    end = start + per_page
    return {
        'items': items[start:end],
        'page': page,
        'per_page': per_page,
        'total': total,
        'pages': pages,
    }
