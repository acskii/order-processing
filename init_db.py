"""Database initialization script.

Reads SQL files from the db/ directory and executes them
against the configured database.
"""

# WIP

import os
import sys
import sqlite3

import psycopg2

from config import config


def get_db_url():
    """Get the database URL from configuration."""
    app_config = config.get('default', config['default'])
    return app_config.SQLALCHEMY_DATABASE_URI


def init_sqlite(db_path, sql_files):
    """Initialize a SQLite database from SQL files."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    for sql_file in sql_files:
        filepath = os.path.join('db', sql_file)
        if not os.path.exists(filepath):
            print(f"  [WARN] {filepath} not found, skipping.")
            continue
        with open(filepath, 'r') as f:
            sql = f.read()
        if sql.strip():
            print(f"  Executing {sql_file}...")
            cursor.executescript(sql)
    conn.commit()
    conn.close()
    print("  Database initialized successfully (SQLite).")


def init_postgres():
    """Initialize a PostgreSQL database from SQL files."""
    from urllib.parse import urlparse

    url = urlparse(os.environ.get('DATABASE_URL', ''))
    db_name = url.path.lstrip('/')
    user = url.username or 'bookstore'
    password = url.password or 'bookstore'
    host = url.hostname or 'localhost'
    port = url.port or 5432

    # Connect to default database to create ours if needed
    conn = psycopg2.connect(dbname='postgres', user=user, password=password, host=host, port=port)
    conn.autocommit = True
    cursor = conn.cursor()

    # Check if database exists
    cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
    if not cursor.fetchone():
        cursor.execute(f"CREATE DATABASE {db_name}")
        print(f"  Created database '{db_name}'.")
    cursor.close()
    conn.close()

    # Now connect to our database and run SQL files
    conn = psycopg2.connect(dbname=db_name, user=user, password=password, host=host, port=port)
    cursor = conn.cursor()
    sql_files = ['schema.sql', 'triggers.sql', 'seed_data.sql']
    for sql_file in sql_files:
        filepath = os.path.join('db', sql_file)
        if not os.path.exists(filepath):
            print(f"  [WARN] {filepath} not found, skipping.")
            continue
        with open(filepath, 'r') as f:
            sql = f.read()
        if sql.strip():
            print(f"  Executing {sql_file}...")
            cursor.executescript(sql)
    conn.commit()
    cursor.close()
    conn.close()
    print("  Database initialized successfully (PostgreSQL).")


def main():
    """Main entry point."""
    db_url = get_db_url()
    print(f"Initializing database: {db_url}")

    if db_url.startswith('sqlite'):
        # Extract path from sqlite:///path.db
        db_path = db_url.replace('sqlite:///', '')
        init_sqlite(db_path, ['schema.sql', 'triggers.sql', 'seed_data.sql'])
    elif db_url.startswith('postgresql'):
        init_postgres()
    else:
        print("ERROR: Unsupported database URL scheme. Use sqlite:/// or postgresql:///")
        sys.exit(1)


if __name__ == '__main__':
    main()
