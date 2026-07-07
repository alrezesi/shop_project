import logging
import sqlite3
from app.database import get_db_connection

# Configure logging for this module
logger = logging.getLogger(__name__)


# ---------- Helper function ----------
def _row_to_dict(row):
    """Convert sqlite3.Row to dict."""
    return dict(row) if row else None


# =========================================
#                PRODUCTS
# =========================================

def get_products():
    """Retrieve all products."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products ORDER BY id")
        rows = cursor.fetchall()
        return [_row_to_dict(row) for row in rows]


def get_product(product_id: int):
    """Retrieve a single product by ID. Returns dict or None if not found."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        return _row_to_dict(row)


def create_product(product_data: dict):
    """Insert a new product. Raises ValueError if ID already exists."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO products (id, name, price, stock) VALUES (?, ?, ?, ?)",
                (product_data['id'], product_data['name'], product_data['price'], product_data['stock'])
            )
        except sqlite3.IntegrityError as e:
            logger.error(f"IntegrityError creating product: {e}")
            raise ValueError(f"Product with ID {product_data['id']} already exists or data invalid.") from e

        # Fetch and return the newly created product
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_data['id'],))
        row = cursor.fetchone()
        logger.info(f"Product created: ID {product_data['id']}")
        return _row_to_dict(row)


def update_product(product_id: int, product_data: dict):
    """Update a product. Raises ValueError if product doesn't exist."""
    # Check existence first
    existing = get_product(product_id)
    if not existing:
        raise ValueError(f"Product with ID {product_id} not found.")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE products SET name = ?, price = ?, stock = ? WHERE id = ?",
            (product_data['name'], product_data['price'], product_data['stock'], product_id)
        )
        logger.info(f"Product updated: ID {product_id}")
        # Fetch and return the updated product
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        return _row_to_dict(row)


def delete_product(product_id: int):
    """Delete a product. Raises ValueError if product doesn't exist."""
    existing = get_product(product_id)
    if not existing:
        raise ValueError(f"Product with ID {product_id} not found.")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        logger.info(f"Product deleted: ID {product_id}")
        return True


# =========================================
#                CUSTOMERS
# =========================================

def get_customers():
    """Retrieve all customers."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers ORDER BY id")
        return [_row_to_dict(row) for row in cursor.fetchall()]


def get_customer(customer_id: int):
    """Retrieve a single customer by ID."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        return _row_to_dict(cursor.fetchone())


def create_customer(customer_data: dict):
    """Insert a new customer. Raises ValueError for duplicate ID or email."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO customers (id, full_name, email, phone) VALUES (?, ?, ?, ?)",
                (customer_data['id'], customer_data['full_name'], customer_data['email'], customer_data['phone'])
            )
        except sqlite3.IntegrityError as e:
            logger.error(f"IntegrityError creating customer: {e}")
            raise ValueError("Customer ID or email already exists.") from e

        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_data['id'],))
        logger.info(f"Customer created: ID {customer_data['id']}")
        return _row_to_dict(cursor.fetchone())


def update_customer(customer_id: int, customer_data: dict):
    """Update a customer. Raises ValueError if not found."""
    if not get_customer(customer_id):
        raise ValueError(f"Customer with ID {customer_id} not found.")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE customers SET full_name = ?, email = ?, phone = ? WHERE id = ?",
            (customer_data['full_name'], customer_data['email'], customer_data['phone'], customer_id)
        )
        logger.info(f"Customer updated: ID {customer_id}")
        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        return _row_to_dict(cursor.fetchone())


def delete_customer(customer_id: int):
    """Delete a customer. Raises ValueError if not found."""
    if not get_customer(customer_id):
        raise ValueError(f"Customer with ID {customer_id} not found.")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
        logger.info(f"Customer deleted: ID {customer_id}")
        return True


# =========================================
#                 ORDERS
# =========================================

def get_orders():
    """Retrieve all orders."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders ORDER BY id")
        return [_row_to_dict(row) for row in cursor.fetchall()]


def get_order(order_id: int):
    """Retrieve a single order by ID."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        return _row_to_dict(cursor.fetchone())


def create_order(order_data: dict):
    """Insert a new order. Raises ValueError for duplicate ID or FK violation."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO orders (id, customer_id, product_id, quantity, order_date) VALUES (?, ?, ?, ?, ?)",
                (order_data['id'], order_data['customer_id'], order_data['product_id'],
                 order_data['quantity'], order_data['order_date'])
            )
        except sqlite3.IntegrityError as e:
            logger.error(f"IntegrityError creating order: {e}")
            raise ValueError("Order ID already exists or invalid customer/product ID.") from e

        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_data['id'],))
        logger.info(f"Order created: ID {order_data['id']}")
        return _row_to_dict(cursor.fetchone())


def update_order(order_id: int, order_data: dict):
    """Update an order. Raises ValueError if not found."""
    if not get_order(order_id):
        raise ValueError(f"Order with ID {order_id} not found.")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE orders SET customer_id = ?, product_id = ?, quantity = ?, order_date = ? WHERE id = ?",
            (order_data['customer_id'], order_data['product_id'], order_data['quantity'], order_data['order_date'], order_id)
        )
        logger.info(f"Order updated: ID {order_id}")
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        return _row_to_dict(cursor.fetchone())


def delete_order(order_id: int):
    """Delete an order. Raises ValueError if not found."""
    if not get_order(order_id):
        raise ValueError(f"Order with ID {order_id} not found.")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
        logger.info(f"Order deleted: ID {order_id}")
        return True