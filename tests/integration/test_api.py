"""
Integration tests for API endpoints.
Tests the full HTTP request/response cycle with a clean test database.
"""

import pytest
from fastapi.testclient import TestClient


class TestProductsAPI:
    """Integration tests for Product endpoints."""

    def test_create_product(self, client: TestClient):
        """Test POST /api/v1/products - creates a product without ID."""
        response = client.post(
            "/api/v1/products",
            json={"name": "API Test Product", "price": 99.99, "stock": 10}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "API Test Product"
        assert data["price"] == 99.99
        assert data["stock"] == 10
        assert "id" in data

    def test_get_products(self, client: TestClient):
        """Test GET /api/v1/products - returns list of products."""
        client.post("/api/v1/products", json={"name": "Product A", "price": 50.0, "stock": 5})
        response = client.get("/api/v1/products")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["name"] == "Product A"

    def test_get_product_by_id(self, client: TestClient):
        """Test GET /api/v1/products/{id} - returns a single product."""
        create_response = client.post(
            "/api/v1/products",
            json={"name": "Product B", "price": 75.0, "stock": 3}
        )
        assert create_response.status_code == 201
        product_id = create_response.json()["id"]

        response = client.get(f"/api/v1/products/{product_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Product B"
        assert data["price"] == 75.0
        assert data["stock"] == 3
        assert data["id"] == product_id

    def test_get_product_not_found(self, client: TestClient):
        """Test GET /api/v1/products/{id} with non-existent ID returns 404."""
        response = client.get("/api/v1/products/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_update_product(self, client: TestClient):
        """Test PUT /api/v1/products/{id} - updates a product."""
        create_response = client.post(
            "/api/v1/products",
            json={"name": "Old Name", "price": 10.0, "stock": 5}
        )
        assert create_response.status_code == 201
        product_id = create_response.json()["id"]

        response = client.put(
            f"/api/v1/products/{product_id}",
            json={"name": "New Name", "price": 20.0}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "New Name"
        assert data["price"] == 20.0
        assert data["stock"] == 5

    def test_delete_product(self, client: TestClient):
        """Test DELETE /api/v1/products/{id} - deletes a product."""
        create_response = client.post(
            "/api/v1/products",
            json={"name": "To Delete", "price": 10.0, "stock": 5}
        )
        assert create_response.status_code == 201
        product_id = create_response.json()["id"]

        response = client.delete(f"/api/v1/products/{product_id}")
        assert response.status_code == 204

        # Verify it's gone
        get_response = client.get(f"/api/v1/products/{product_id}")
        assert get_response.status_code == 404

    def test_search_products(self, client: TestClient):
        """Test GET /api/v1/products/search with filters."""
        # Create test products
        for name, price in [("Laptop", 1200.0), ("Phone", 800.0), ("Tablet", 400.0)]:
            client.post("/api/v1/products", json={"name": name, "price": price, "stock": 10})

        # Search by name
        response = client.get("/api/v1/products/search?name=laptop")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["name"] == "Laptop"

        # Search by price range
        response = client.get("/api/v1/products/search?min_price=500&max_price=1000")
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["name"] == "Phone"

        # Search with pagination
        response = client.get("/api/v1/products/search?page=1&page_size=2")
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert len(data["items"]) == 2

    # ---------- Additional tests for missing coverage ----------

    def test_update_product_not_found(self, client: TestClient):
        """PUT /products/{id} with non-existent ID returns 404."""
        response = client.put("/api/v1/products/99999", json={"name": "New"})
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_delete_product_not_found(self, client: TestClient):
        """DELETE /products/{id} with non-existent ID returns 404."""
        response = client.delete("/api/v1/products/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]


class TestCustomersAPI:
    """Integration tests for Customer endpoints."""

    def test_create_customer(self, client: TestClient):
        """Test POST /api/v1/customers - creates a customer without ID."""
        response = client.post(
            "/api/v1/customers",
            json={"full_name": "Alice Johnson", "email": "alice@test.com", "phone": "123456789"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["full_name"] == "Alice Johnson"
        assert data["email"] == "alice@test.com"
        assert "id" in data

    def test_create_customer_duplicate_email(self, client: TestClient):
        """Test POST /api/v1/customers - duplicate email returns 400."""
        # First customer
        client.post(
            "/api/v1/customers",
            json={"full_name": "First User", "email": "duplicate@test.com", "phone": "111"}
        )

        # Second customer with same email
        response = client.post(
            "/api/v1/customers",
            json={"full_name": "Second User", "email": "duplicate@test.com", "phone": "222"}
        )
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]

    def test_get_customers(self, client: TestClient):
        """Test GET /api/v1/customers - returns list of customers."""
        client.post(
            "/api/v1/customers",
            json={"full_name": "Bob Smith", "email": "bob@test.com", "phone": "555"}
        )

        response = client.get("/api/v1/customers")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["full_name"] == "Bob Smith"

    def test_search_customers_by_name(self, client: TestClient):
        """Test GET /api/v1/customers/search - search by name."""
        client.post("/api/v1/customers", json={"full_name": "John Doe", "email": "john@test.com", "phone": "111"})
        client.post("/api/v1/customers", json={"full_name": "Jane Doe", "email": "jane@test.com", "phone": "222"})

        response = client.get("/api/v1/customers/search?name=Jane")
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["full_name"] == "Jane Doe"

    def test_search_customers_by_email(self, client: TestClient):
        """Test GET /api/v1/customers/search - search by exact email."""
        email = "alice@search.com"
        client.post("/api/v1/customers", json={"full_name": "Alice", "email": email, "phone": "123"})

        response = client.get(f"/api/v1/customers/search?email={email}")
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["email"] == email

    # ---------- Additional tests for missing coverage ----------

    def test_update_customer_not_found(self, client: TestClient):
        """PUT /customers/{id} with non-existent ID returns 404."""
        response = client.put("/api/v1/customers/99999", json={"full_name": "New"})
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_update_customer_duplicate_email(self, client: TestClient):
        """PUT /customers/{id} with email already used by another customer returns 400."""
        # Create two customers
        client.post("/api/v1/customers", json={"full_name": "First", "email": "first@test.com", "phone": "111"})
        client.post("/api/v1/customers", json={"full_name": "Second", "email": "second@test.com", "phone": "222"})

        # Try to change first customer's email to second customer's email
        response = client.put("/api/v1/customers/1", json={"email": "second@test.com"})
        assert response.status_code == 400
        assert "already used" in response.json()["detail"]

    def test_delete_customer_not_found(self, client: TestClient):
        """DELETE /customers/{id} with non-existent ID returns 404."""
        response = client.delete("/api/v1/customers/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]


class TestOrdersAPI:
    """Integration tests for Order endpoints (with business logic)."""

    def test_create_order_success(self, client: TestClient):
        """Test POST /api/v1/orders - creates an order and decreases stock."""
        # Create customer
        customer = client.post(
            "/api/v1/customers",
            json={"full_name": "Order Customer", "email": "order@test.com", "phone": "123"}
        ).json()

        # Create product with stock
        product = client.post(
            "/api/v1/products",
            json={"name": "Order Product", "price": 100.0, "stock": 10}
        ).json()

        # Place order
        response = client.post(
            "/api/v1/orders",
            json={"customer_id": customer["id"], "product_id": product["id"], "quantity": 3, "order_date": "2026-07-12"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["quantity"] == 3
        assert data["customer_id"] == customer["id"]
        assert "id" in data

        # Verify stock decreased
        product_after = client.get(f"/api/v1/products/{product['id']}").json()
        assert product_after["stock"] == 7

    def test_create_order_insufficient_stock(self, client: TestClient):
        """Test POST /api/v1/orders - insufficient stock returns 400."""
        # Create customer
        customer = client.post(
            "/api/v1/customers",
            json={"full_name": "Low Stock Customer", "email": "low@test.com", "phone": "123"}
        ).json()

        # Create product with low stock
        product = client.post(
            "/api/v1/products",
            json={"name": "Limited Stock", "price": 50.0, "stock": 2}
        ).json()

        # Try to order more than available
        response = client.post(
            "/api/v1/orders",
            json={"customer_id": customer["id"], "product_id": product["id"], "quantity": 5, "order_date": "2026-07-12"}
        )
        assert response.status_code == 400
        assert "Insufficient stock" in response.json()["detail"]

        # Verify stock unchanged
        product_after = client.get(f"/api/v1/products/{product['id']}").json()
        assert product_after["stock"] == 2

    def test_cancel_order(self, client: TestClient):
        """Test POST /api/v1/orders/{id}/cancel - cancels order and restores stock."""
        # Create customer
        customer = client.post(
            "/api/v1/customers",
            json={"full_name": "Cancel Customer", "email": "cancel@test.com", "phone": "123"}
        ).json()

        # Create product with stock
        product = client.post(
            "/api/v1/products",
            json={"name": "Cancel Product", "price": 75.0, "stock": 10}
        ).json()

        # Place order
        order = client.post(
            "/api/v1/orders",
            json={"customer_id": customer["id"], "product_id": product["id"], "quantity": 4, "order_date": "2026-07-12"}
        ).json()
        order_id = order["id"]

        # Verify stock decreased
        product_after = client.get(f"/api/v1/products/{product['id']}").json()
        assert product_after["stock"] == 6

        # Cancel order
        response = client.post(f"/api/v1/orders/{order_id}/cancel")
        assert response.status_code == 200
        assert "cancelled successfully" in response.json()["message"]

        # Verify stock restored
        product_after = client.get(f"/api/v1/products/{product['id']}").json()
        assert product_after["stock"] == 10

        # Verify order deleted
        get_response = client.get(f"/api/v1/orders/{order_id}")
        assert get_response.status_code == 404

    def test_cancel_order_not_found(self, client: TestClient):
        """Test POST /api/v1/orders/{id}/cancel - non-existent order returns 404."""
        response = client.post("/api/v1/orders/99999/cancel")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_get_orders(self, client: TestClient):
        """Test GET /api/v1/orders - returns list of orders."""
        # Create customer
        customer = client.post(
            "/api/v1/customers",
            json={"full_name": "Get Orders", "email": "get@test.com", "phone": "123"}
        ).json()

        # Create product
        product = client.post(
            "/api/v1/products",
            json={"name": "Get Product", "price": 100.0, "stock": 10}
        ).json()

        # Create an order
        client.post(
            "/api/v1/orders",
            json={"customer_id": customer["id"], "product_id": product["id"], "quantity": 1, "order_date": "2026-07-12"}
        )

        # Get all orders
        response = client.get("/api/v1/orders")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert "id" in data[0]
        assert data[0]["customer_id"] == customer["id"]

    def test_get_orders_by_customer(self, client: TestClient):
        """Test GET /api/v1/orders/customer/{customer_id} - orders for specific customer."""
        # Create two customers
        cust1 = client.post(
            "/api/v1/customers",
            json={"full_name": "Customer One", "email": "one@test.com", "phone": "111"}
        ).json()
        cust2 = client.post(
            "/api/v1/customers",
            json={"full_name": "Customer Two", "email": "two@test.com", "phone": "222"}
        ).json()

        # Create product
        product = client.post(
            "/api/v1/products",
            json={"name": "Test Product", "price": 50.0, "stock": 10}
        ).json()

        # Place orders for both customers
        client.post(
            "/api/v1/orders",
            json={"customer_id": cust1["id"], "product_id": product["id"], "quantity": 1, "order_date": "2026-07-12"}
        )
        client.post(
            "/api/v1/orders",
            json={"customer_id": cust2["id"], "product_id": product["id"], "quantity": 2, "order_date": "2026-07-12"}
        )

        # Get orders for customer1
        response = client.get(f"/api/v1/orders/customer/{cust1['id']}")
        data = response.json()
        assert len(data) == 1
        assert data[0]["customer_id"] == cust1["id"]
        assert data[0]["quantity"] == 1

        # Get orders for customer2
        response = client.get(f"/api/v1/orders/customer/{cust2['id']}")
        data = response.json()
        assert len(data) == 1
        assert data[0]["customer_id"] == cust2["id"]
        assert data[0]["quantity"] == 2

    def test_filter_orders_by_date(self, client: TestClient):
        """Test GET /api/v1/orders/filter - filter orders by date range."""
        # Create customer
        customer = client.post(
            "/api/v1/customers",
            json={"full_name": "Filter Test", "email": "filter@test.com", "phone": "123"}
        ).json()

        # Create product
        product = client.post(
            "/api/v1/products",
            json={"name": "Filter Product", "price": 100.0, "stock": 10}
        ).json()

        # Create orders with different dates
        for date, qty in [("2026-07-10", 1), ("2026-07-12", 2), ("2026-07-14", 3)]:
            client.post(
                "/api/v1/orders",
                json={"customer_id": customer["id"], "product_id": product["id"], "quantity": qty, "order_date": date}
            )

        # Filter by date range (should return only July 12 order)
        response = client.get("/api/v1/orders/filter?start_date=2026-07-11&end_date=2026-07-13")
        data = response.json()
        assert len(data["items"]) == 1
        assert data["items"][0]["quantity"] == 2

        # Filter with pagination
        response = client.get("/api/v1/orders/filter?start_date=2026-07-01&end_date=2026-07-31&page=1&page_size=2")
        data = response.json()
        assert data["total"] == 3
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert len(data["items"]) == 2

    # ---------- Additional tests for missing coverage ----------

    def test_create_order_product_not_found(self, client: TestClient):
        """POST /orders with non-existent product ID returns 404."""
        customer = client.post(
            "/api/v1/customers",
            json={"full_name": "Test", "email": "test@test.com", "phone": "123"}
        ).json()
        response = client.post(
            "/api/v1/orders",
            json={"customer_id": customer["id"], "product_id": 99999, "quantity": 1, "order_date": "2026-07-12"}
        )
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_create_order_invalid_customer_foreign_key(self, client: TestClient):
        """POST /orders with invalid customer ID (FK violation) returns 400."""
        product = client.post(
            "/api/v1/products",
            json={"name": "Test", "price": 10, "stock": 5}
        ).json()
        response = client.post(
            "/api/v1/orders",
            json={"customer_id": 99999, "product_id": product["id"], "quantity": 1, "order_date": "2026-07-12"}
        )
        assert response.status_code == 400
        assert "Invalid customer or product ID" in response.json()["detail"]

    def test_root_endpoint(self, client: TestClient):
        """Test GET / - root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()

    def test_health_endpoint(self, client: TestClient):
        """Test GET /health - health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"