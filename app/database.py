# app/database.py

import sqlite3
from contextlib import contextmanager

# Path to the SQLite database file
DATABASE_PATH = "store.db"


@contextmanager
def get_db_connection():
    """
    Context manager for database connections.
    Automatically handles commit, rollback on error, and closing the connection.
    Usage:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(...)
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()  # Auto-commit if no exception occurs
    except Exception:
        conn.rollback()  # Rollback on any error
        raise  # Re-raise the exception to the caller
    finally:
        conn.close()  # Always close the connection


def create_tables():
    """
    Create the three required tables if they do not already exist.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Create products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL
            )
        """)

        # Create customers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT
            )
        """)

        # Create orders table with foreign key constraints
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                order_date TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        """)


# For testing table creation
if __name__ == "__main__":
    print("Creating database tables...")
    create_tables()
    print(f"Tables created successfully! Database file: {DATABASE_PATH}")