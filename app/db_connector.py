"""MySQL database connection for the Bookstore app.

Exports a SQLAlchemy engine configured via the DATABASE_URL
environment variable (or config.py default). Routes and
query functions import from here to execute SQL against MySQL.
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker

from config import Config

url = os.environ.get('DATABASE_URL', Config.DATABASE_URL)
_engine = create_engine(url, echo=False)
_session = scoped_session(sessionmaker(bind=_engine, autoflush=False))

def get_session():
    return _session()

def get_connection():
    return _engine.connect()

def remove_session():
    _session.remove()