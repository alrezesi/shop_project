# app/database.py

import sqlite3

# Path to the SQLite database file (will be created in the project root)
DATABASE_PATH = "store.db"


def get_db_connection():
    """
    Create and return a connection to the SQLite database.
    Sets row_factory to sqlite3.Row to enable column access by name (e.g., row['name']).
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Access columns by name instead of index
    return conn


def create_tables():
    """
    Create the three required tables if they do not already exist:
    - products
    - customers
    - orders

    Uses IF NOT EXISTS to prevent errors on re-runs.
    """
    conn = get_db_connection()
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

    conn.commit()  # Save changes
    conn.close()   # Close the connection


# This block allows you to test the table creation directly by running:
# python -m app.database
if __name__ == "__main__":
    print("Creating database tables...")
    create_tables()
    print(f"Tables created successfully! Database file: {DATABASE_PATH}")