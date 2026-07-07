from app.database import get_db_connection


#  Helper function
def _row_to_dict(row):
    """
    Convert a sqlite3.Row object to a standard Python dictionary.
    This makes it easy to pass data to Pydantic models.
    """
    return dict(row) if row else None


# =========================================
#                PRODUCTS
# =========================================

def get_products():
    """
    Retrieve all products from the database.
    Returns:
        list: A list of product dictionaries.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return [_row_to_dict(row) for row in rows]


def get_product(product_id: int):
    """
    Retrieve a single product by its ID.
    Returns:
        dict: Product data, or None if not found.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    row = cursor.fetchone()
    conn.close()
    return _row_to_dict(row)


def create_product(product_data: dict):
    """
    Insert a new product into the database.
    Args:
        product_data (dict): Must contain 'id', 'name', 'price', 'stock'.
    Returns:
        dict: The newly created product, or None if creation failed.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO products (id, name, price, stock) VALUES (?, ?, ?, ?)",
            (product_data['id'], product_data['name'], product_data['price'], product_data['stock'])
        )
        conn.commit()
    except Exception as e:
        print(f"Error creating product: {e}")
        conn.close()
        return None
    conn.close()
    # Fetch and return the newly inserted product
    return get_product(product_data['id'])


def update_product(product_id: int, product_data: dict):
    """
    Update an existing product in the database.
    Returns:
        dict: The updated product, or None if not found.
    """
    # Check if product exists first
    existing = get_product(product_id)
    if not existing:
        return None

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE products SET name = ?, price = ?, stock = ? WHERE id = ?",
        (product_data['name'], product_data['price'], product_data['stock'], product_id)
    )
    conn.commit()
    conn.close()
    return get_product(product_id)


def delete_product(product_id: int):
    """
    Delete a product from the database by its ID.
    Returns:
        bool: True if deleted successfully, False if not found.
    """
    existing = get_product(product_id)
    if not existing:
        return False

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return True


# =========================================
#                CUSTOMERS
# =========================================

def get_customers():
    """Retrieve all customers."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customers ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return [_row_to_dict(row) for row in rows]


def get_customer(customer_id: int):
    """Retrieve a single customer by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
    row = cursor.fetchone()
    conn.close()
    return _row_to_dict(row)


def create_customer(customer_data: dict):
    """Insert a new customer into the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO customers (id, full_name, email, phone) VALUES (?, ?, ?, ?)",
            (customer_data['id'], customer_data['full_name'], customer_data['email'], customer_data['phone'])
        )
        conn.commit()
    except Exception as e:
        print(f"Error creating customer: {e}")
        conn.close()
        return None
    conn.close()
    return get_customer(customer_data['id'])


def update_customer(customer_id: int, customer_data: dict):
    """Update an existing customer."""
    existing = get_customer(customer_id)
    if not existing:
        return None

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE customers SET full_name = ?, email = ?, phone = ? WHERE id = ?",
        (customer_data['full_name'], customer_data['email'], customer_data['phone'], customer_id)
    )
    conn.commit()
    conn.close()
    return get_customer(customer_id)


def delete_customer(customer_id: int):
    """Delete a customer by ID."""
    existing = get_customer(customer_id)
    if not existing:
        return False

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
    conn.commit()
    conn.close()
    return True


# =========================================
#                 ORDERS
# =========================================

def get_orders():
    """Retrieve all orders."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return [_row_to_dict(row) for row in rows]


def get_order(order_id: int):
    """Retrieve a single order by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    row = cursor.fetchone()
    conn.close()
    return _row_to_dict(row)


def create_order(order_data: dict):
    """Insert a new order into the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO orders (id, customer_id, product_id, quantity, order_date) VALUES (?, ?, ?, ?, ?)",
            (order_data['id'], order_data['customer_id'], order_data['product_id'],
             order_data['quantity'], order_data['order_date'])
        )
        conn.commit()
    except Exception as e:
        print(f"Error creating order: {e}")
        conn.close()
        return None
    conn.close()
    return get_order(order_data['id'])


def update_order(order_id: int, order_data: dict):
    """Update an existing order."""
    existing = get_order(order_id)
    if not existing:
        return None

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE orders SET customer_id = ?, product_id = ?, quantity = ?, order_date = ? WHERE id = ?",
        (order_data['customer_id'], order_data['product_id'], order_data['quantity'], order_data['order_date'], order_id)
    )
    conn.commit()
    conn.close()
    return get_order(order_id)


def delete_order(order_id: int):
    """Delete an order by ID."""
    existing = get_order(order_id)
    if not existing:
        return False

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()
    return True