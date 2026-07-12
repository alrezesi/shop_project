"""
Unit tests for Repository layer.
Tests all CRUD operations and custom repository methods.
"""

import pytest
from app.repositories import (
    ProductRepository,
    CustomerRepository,
    OrderRepository,
)
from app.models_sqlalchemy import Product, Customer, Order


class TestProductRepository:
    """Test cases for ProductRepository."""

    def test_create_product(self, db_session):
        """Test creating a new product."""
        repo = ProductRepository(db_session)
        product = repo.create(
            id=1,
            name="Test Product",
            price=99.99,
            stock=5
        )
        assert product.id == 1
        assert product.name == "Test Product"
        assert product.price == 99.99
        assert product.stock == 5

    def test_get_product(self, db_session):
        """Test retrieving a product by ID."""
        repo = ProductRepository(db_session)
        repo.create(id=1, name="Test Product", price=99.99, stock=5)
        product = repo.get(1)
        assert product is not None
        assert product.name == "Test Product"

    def test_get_all_products(self, db_session):
        """Test retrieving all products."""
        repo = ProductRepository(db_session)
        repo.create(id=1, name="Product 1", price=10.0, stock=5)
        repo.create(id=2, name="Product 2", price=20.0, stock=3)
        products = repo.get_all()
        assert len(products) == 2

    def test_update_product(self, db_session):
        """Test updating a product."""
        repo = ProductRepository(db_session)
        repo.create(id=1, name="Old Name", price=10.0, stock=5)
        updated = repo.update(1, name="New Name", price=15.0)
        assert updated is not None
        assert updated.name == "New Name"
        assert updated.price == 15.0

    def test_delete_product(self, db_session):
        """Test deleting a product."""
        repo = ProductRepository(db_session)
        repo.create(id=1, name="Test Product", price=10.0, stock=5)
        deleted = repo.delete(1)
        assert deleted is True
        assert repo.get(1) is None

    def test_get_by_name(self, db_session):
        """Test finding a product by name."""
        repo = ProductRepository(db_session)
        repo.create(id=1, name="Unique Product", price=10.0, stock=5)
        product = repo.get_by_name("Unique Product")
        assert product is not None
        assert product.id == 1

    def test_get_by_price_range(self, db_session):
        """Test filtering products by price range."""
        repo = ProductRepository(db_session)
        repo.create(id=1, name="Cheap", price=5.0, stock=5)
        repo.create(id=2, name="Medium", price=15.0, stock=5)
        repo.create(id=3, name="Expensive", price=25.0, stock=5)
        products = repo.get_by_price_range(10.0, 20.0)
        assert len(products) == 1
        assert products[0].name == "Medium"

    def test_get_in_stock(self, db_session):
        """Test getting products with stock > 0."""
        repo = ProductRepository(db_session)
        repo.create(id=1, name="In Stock", price=10.0, stock=5)
        repo.create(id=2, name="Out of Stock", price=20.0, stock=0)
        products = repo.get_in_stock()
        assert len(products) == 1
        assert products[0].name == "In Stock"

    def test_decrease_stock(self, db_session):
        """Test decreasing product stock."""
        repo = ProductRepository(db_session)
        repo.create(id=1, name="Test", price=10.0, stock=10)
        updated = repo.decrease_stock(1, 3)
        assert updated is not None
        assert updated.stock == 7
        # Try to decrease more than available
        failed = repo.decrease_stock(1, 10)
        assert failed is None

    def test_increase_stock(self, db_session):
        """Test increasing product stock."""
        repo = ProductRepository(db_session)
        repo.create(id=1, name="Test", price=10.0, stock=5)
        updated = repo.increase_stock(1, 3)
        assert updated is not None
        assert updated.stock == 8

    # ---------- Additional tests for missing coverage ----------

    def test_get_by_name_not_found(self, db_session):
        repo = ProductRepository(db_session)
        assert repo.get_by_name("NonExistent") is None

    def test_get_by_price_range_empty(self, db_session):
        repo = ProductRepository(db_session)
        assert repo.get_by_price_range(1000, 2000) == []

    def test_get_in_stock_empty(self, db_session):
        repo = ProductRepository(db_session)
        assert repo.get_in_stock() == []

    def test_decrease_stock_product_not_found(self, db_session):
        repo = ProductRepository(db_session)
        assert repo.decrease_stock(99999, 5) is None

    def test_increase_stock_product_not_found(self, db_session):
        repo = ProductRepository(db_session)
        assert repo.increase_stock(99999, 5) is None

    def test_update_nonexistent(self, db_session):
        repo = ProductRepository(db_session)
        result = repo.update(99999, name="New")
        assert result is None

    def test_delete_nonexistent(self, db_session):
        repo = ProductRepository(db_session)
        result = repo.delete(99999)
        assert result is False


class TestCustomerRepository:
    """Test cases for CustomerRepository."""

    def test_create_customer(self, db_session):
        repo = CustomerRepository(db_session)
        customer = repo.create(
            id=1,
            full_name="Jane Doe",
            email="jane@test.com",
            phone="987654321"
        )
        assert customer.id == 1
        assert customer.full_name == "Jane Doe"
        assert customer.email == "jane@test.com"

    def test_get_by_email(self, db_session):
        repo = CustomerRepository(db_session)
        repo.create(id=1, full_name="Test User", email="test@email.com", phone="123")
        customer = repo.get_by_email("test@email.com")
        assert customer is not None
        assert customer.full_name == "Test User"

    def test_search_by_name(self, db_session):
        repo = CustomerRepository(db_session)
        repo.create(id=1, full_name="John Smith", email="john@test.com", phone="123")
        repo.create(id=2, full_name="Jane Smith", email="jane@test.com", phone="456")
        results = repo.search_by_name("Smith")
        assert len(results) == 2
        results = repo.search_by_name("Jane")
        assert len(results) == 1

    def test_get_by_email_not_found(self, db_session):
        repo = CustomerRepository(db_session)
        assert repo.get_by_email("notfound@test.com") is None

    def test_search_by_name_empty(self, db_session):
        repo = CustomerRepository(db_session)
        assert repo.search_by_name("NonExistent") == []


class TestOrderRepository:
    """Test cases for OrderRepository."""

    def test_create_order(self, db_session):
        # Need customer and product first
        customer_repo = CustomerRepository(db_session)
        product_repo = ProductRepository(db_session)
        customer_repo.create(id=1, full_name="Test", email="test@test.com", phone="123")
        product_repo.create(id=1, name="Test Product", price=10.0, stock=5)

        order_repo = OrderRepository(db_session)
        order = order_repo.create(
            id=1,
            customer_id=1,
            product_id=1,
            quantity=2,
            order_date="2026-07-12"
        )
        assert order.id == 1
        assert order.customer_id == 1
        assert order.product_id == 1
        assert order.quantity == 2

    def test_get_by_customer(self, db_session):
        customer_repo = CustomerRepository(db_session)
        product_repo = ProductRepository(db_session)
        order_repo = OrderRepository(db_session)
        customer_repo.create(id=1, full_name="Test", email="test@test.com", phone="123")
        product_repo.create(id=1, name="Product", price=10.0, stock=5)
        order_repo.create(id=1, customer_id=1, product_id=1, quantity=2, order_date="2026-07-12")
        orders = order_repo.get_by_customer(1)
        assert len(orders) == 1
        assert orders[0].id == 1

    def test_get_by_product(self, db_session):
        customer_repo = CustomerRepository(db_session)
        product_repo = ProductRepository(db_session)
        order_repo = OrderRepository(db_session)
        customer_repo.create(id=1, full_name="Test", email="test@test.com", phone="123")
        product_repo.create(id=1, name="Product", price=10.0, stock=5)
        order_repo.create(id=1, customer_id=1, product_id=1, quantity=2, order_date="2026-07-12")
        orders = order_repo.get_by_product(1)
        assert len(orders) == 1

    def test_get_by_date_range(self, db_session):
        customer_repo = CustomerRepository(db_session)
        product_repo = ProductRepository(db_session)
        order_repo = OrderRepository(db_session)
        customer_repo.create(id=1, full_name="Test", email="test@test.com", phone="123")
        product_repo.create(id=1, name="Product", price=10.0, stock=5)
        order_repo.create(id=1, customer_id=1, product_id=1, quantity=2, order_date="2026-07-12")
        orders = order_repo.get_by_date_range("2026-07-01", "2026-07-31")
        assert len(orders) == 1

    def test_get_by_customer_empty(self, db_session):
        repo = OrderRepository(db_session)
        assert repo.get_by_customer(99999) == []

    def test_get_by_product_empty(self, db_session):
        repo = OrderRepository(db_session)
        assert repo.get_by_product(99999) == []