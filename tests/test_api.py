from app import crud


# ---------- Helper to seed data once per test ----------
def seed_test_data():
    """Insert minimal data needed for order tests."""
    crud.create_customer({"id": 1, "full_name": "API User", "email": "api@test.com", "phone": "000"})
    crud.create_product({"id": 1, "name": "API Product", "price": 50.0, "stock": 10})
    crud.create_order({"id": 1, "customer_id": 1, "product_id": 1, "quantity": 1, "order_date": "2026-01-01"})


#  Test: Products API
def test_get_products_empty(client, test_db):
    """Initially, the list should be empty."""
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json() == []


def test_create_and_get_product(client, test_db):
    """Test POST and GET for products."""
    # POST
    payload = {"id": 10, "name": "API Laptop", "price": 1200.0, "stock": 2}
    response = client.post("/products", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "API Laptop"

    # GET by ID
    response = client.get("/products/10")
    assert response.status_code == 200
    assert response.json()["price"] == 1200.0

    # GET all
    response = client.get("/products")
    assert len(response.json()) == 1


def test_update_and_delete_product(client, test_db):
    """Test PUT and DELETE for products."""
    # Create first
    client.post("/products", json={"id": 20, "name": "Old Name", "price": 100, "stock": 5})

    # Update
    update_payload = {"id": 20, "name": "New Name", "price": 150, "stock": 3}
    response = client.put("/products/20", json=update_payload)
    assert response.status_code == 200
    assert response.json()["name"] == "New Name"

    # Delete
    response = client.delete("/products/20")
    assert response.status_code == 204  # No Content

    # Try to get deleted item (should 404)
    response = client.get("/products/20")
    assert response.status_code == 404
    assert response.json()["detail"] == "Product with ID 20 not found."


#  Test: Customers API
def test_customer_api(client, test_db):
    # Create
    payload = {"id": 5, "full_name": "Bob", "email": "bob@b.com", "phone": "999"}
    response = client.post("/customers", json=payload)
    assert response.status_code == 201

    # Get
    response = client.get("/customers/5")
    assert response.status_code == 200
    assert response.json()["full_name"] == "Bob"

    # Delete
    response = client.delete("/customers/5")
    assert response.status_code == 204


#  Test: Orders API
def test_order_api(client, test_db):
    # Seed necessary relations (customer & product) first
    seed_test_data()

    # Create an order
    payload = {"id": 2, "customer_id": 1, "product_id": 1, "quantity": 3, "order_date": "2026-02-01"}
    response = client.post("/orders", json=payload)
    assert response.status_code == 201
    assert response.json()["quantity"] == 3

    # Get order
    response = client.get("/orders/2")
    assert response.status_code == 200
    assert response.json()["order_date"] == "2026-02-01"

    # Update order
    update_payload = {"id": 2, "customer_id": 1, "product_id": 1, "quantity": 10, "order_date": "2026-02-02"}
    response = client.put("/orders/2", json=update_payload)
    assert response.status_code == 200
    assert response.json()["quantity"] == 10

    # Delete
    response = client.delete("/orders/2")
    assert response.status_code == 204


#  Test: 404 Not Found
def test_not_found(client, test_db):
    """Test that invalid IDs return 404."""
    response = client.get("/products/999")
    assert response.status_code == 404

    response = client.delete("/customers/999")
    assert response.status_code == 404

    # Test duplicate ID (400 Bad Request)
    client.post("/products", json={"id": 1, "name": "First", "price": 1, "stock": 1})
    response = client.post("/products", json={"id": 1, "name": "Second", "price": 2, "stock": 2})
    assert response.status_code == 400