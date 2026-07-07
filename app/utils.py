import pandas as pd
from app.database import get_db_connection


def load_csv_to_table(csv_file_path: str, table_name: str) -> int:
    """
    Read a CSV file using pandas and load its data into the specified SQLite table.
    It first deletes all existing data in the table to avoid duplicates,
    then appends the new data.

    Args:
        csv_file_path (str): Path to the CSV file (e.g., 'data/products.csv')
        table_name (str): Name of the target table in SQLite (e.g., 'products')

    Returns:
        int: Number of rows inserted into the table.
    """
    # Read CSV file using pandas
    df = pd.read_csv(csv_file_path)

    # Get database connection
    conn = get_db_connection()
    cursor = conn.cursor()

    # Clear existing data from the table to prevent duplicates
    cursor.execute(f"DELETE FROM {table_name}")
    conn.commit()

    # Write the DataFrame to the SQLite table
    # if_exists='append' adds the new data without changing the table schema
    df.to_sql(table_name, conn, if_exists='append', index=False)

    # Get the number of rows inserted
    rows_inserted = len(df)

    # Close the connection
    conn.close()

    return rows_inserted


def load_all_data():
    """
    Load all three CSV files (products, customers, orders) into the database.
    This is the main function to be called during application startup or setup.
    """
    print("Starting data load from CSV files...")

    # Load products
    product_count = load_csv_to_table("data/products.csv", "products")
    print(f" Loaded {product_count} products.")

    # Load customers
    customer_count = load_csv_to_table("data/customers.csv", "customers")
    print(f" Loaded {customer_count} customers.")

    # Load orders
    order_count = load_csv_to_table("data/orders.csv", "orders")
    print(f" Loaded {order_count} orders.")

    print("All data loaded successfully into store.db!")


# This block allows you to test the data loading directly by running:
# python -m app.utils
if __name__ == "__main__":
    load_all_data()