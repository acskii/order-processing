"""MySQL database connection for the Bookstore app.

Exports a SQLAlchemy engine configured via the DATABASE_URL
environment variable (or config.py default). Routes and
query functions import from here to execute SQL against MySQL.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import Config


def get_engine():
    """Create and return a MySQL database engine.

    Reads DATABASE_URL from environment; falls back to config default.

    Returns:
        SQLAlchemy engine instance.
    """
    url = os.environ.get('DATABASE_URL', Config.DATABASE_URL)
    return create_engine(url, echo=False)


def get_session():
    """Create and return a new ORM session bound to the engine.

    Returns:
        SQLAlchemy session instance.
    """
    engine = get_engine()
    Session = sessionmaker(bind=engine)
    return Session()


def get_connection():
    """Return a low-level connection from the engine pool.

    Usage:
        with get_connection() as conn:
            result = conn.execute(text('SELECT ...'))

    Returns:
        SQLAlchemy connection context manager.
    """
    engine = get_engine()
    return engine.connect()
