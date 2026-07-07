import pytest
from app import crud


#  Test: Products
def test_product_crud(test_db):
    """Test full CRUD operations for products."""
    # 1. Initially, the table should be empty
    assert crud.get_products() == []

    # 2. Create a product
    new_product = {"id": 1, "name": "Test Laptop", "price": 999.99, "stock": 5}
    created = crud.create_product(new_product)
    assert created is not None
    assert created["name"] == "Test Laptop"
    assert created["price"] == 999.99

    # 3. Get all products (should have 1 item)
    all_products = crud.get_products()
    assert len(all_products) == 1
    assert all_products[0]["id"] == 1

    # 4. Get product by ID
    product = crud.get_product(1)
    assert product is not None
    assert product["name"] == "Test Laptop"

    # 5. Update the product
    updated_data = {"name": "Updated Laptop", "price": 899.99, "stock": 3}
    updated = crud.update_product(1, updated_data)
    assert updated is not None
    assert updated["name"] == "Updated Laptop"
    assert updated["price"] == 899.99

    # 6. Delete the product
    delete_result = crud.delete_product(1)
    assert delete_result is True

    # 7. Verify it no longer exists
    assert crud.get_product(1) is None
    assert crud.get_products() == []

    # 8. Try to delete again (should raise ValueError)
    with pytest.raises(ValueError, match="Product with ID 999 not found."):
        crud.delete_product(999)

    # 9. Try to update a non-existent product (should raise ValueError)
    with pytest.raises(ValueError, match="Product with ID 999 not found."):
        crud.update_product(999, {"name": "x", "price": 1, "stock": 1})


#  Test: Customers
def test_customer_crud(test_db):
    """Test CRUD operations for customers."""
    # Create
    data = {"id": 1, "full_name": "John Doe", "email": "john@test.com", "phone": "123456"}
    created = crud.create_customer(data)
    assert created["full_name"] == "John Doe"

    # Update
    updated = crud.update_customer(1, {"full_name": "Jane Doe", "email": "jane@test.com", "phone": "654321"})
    assert updated["full_name"] == "Jane Doe"

    # Get & Delete
    assert crud.get_customer(1) is not None
    assert crud.delete_customer(1) is True
    assert crud.get_customer(1) is None

    # Try to delete non-existent
    with pytest.raises(ValueError):
        crud.delete_customer(999)


#  Test: Orders
def test_order_crud(test_db):
    """Test CRUD operations for orders."""
    # We need a customer and product to exist first (due to foreign keys)
    crud.create_customer({"id": 1, "full_name": "Alice", "email": "a@a.com", "phone": "111"})
    crud.create_product({"id": 1, "name": "Item", "price": 10.0, "stock": 1})

    # Create order
    order_data = {"id": 1, "customer_id": 1, "product_id": 1, "quantity": 2, "order_date": "2026-01-01"}
    created = crud.create_order(order_data)
    assert created["quantity"] == 2

    # Update
    updated = crud.update_order(1, {"customer_id": 1, "product_id": 1, "quantity": 5, "order_date": "2026-01-02"})
    assert updated["quantity"] == 5

    # Delete
    assert crud.delete_order(1) is True
    assert crud.get_order(1) is None

    # Try to delete non-existent
    with pytest.raises(ValueError):
        crud.delete_order(999)


#  Test: Duplicate ID (Integrity Error)
def test_create_duplicate(test_db):
    """Test that creating a duplicate ID raises ValueError."""
    crud.create_product({"id": 1, "name": "First", "price": 1.0, "stock": 1})

    with pytest.raises(ValueError, match="Product with ID 1 already exists"):
        crud.create_product({"id": 1, "name": "Second", "price": 2.0, "stock": 2})