"""
Unit tests for Service layer.
Tests business logic with mocked repositories.
"""

import pytest
from unittest.mock import Mock, patch

from app.services import ProductService, CustomerService, OrderService
from app.schemas import ProductCreate, CustomerCreate, OrderCreate
from app.models_sqlalchemy import Product


class TestProductService:
    """Test cases for ProductService."""

    @patch('app.repositories.ProductRepository')
    def test_create_product_success(self, mock_repo_class, db_session):
        """Test creating a product successfully."""
        # Create a real Product object to return
        mock_product = Product(id=1, name="Test Product", price=99.99, stock=5)

        # Setup mock repository
        mock_repo = Mock()
        mock_repo.get_by_name.return_value = None
        mock_repo.create.return_value = mock_product

        # Create service with mocked repository
        service = ProductService(db_session)
        service.repository = mock_repo

        product_data = ProductCreate(name="Test Product", price=99.99, stock=5)
        product = service.create_product(product_data)

        assert product is not None
        assert product.name == "Test Product"
        assert product.price == 99.99

    @patch('app.repositories.ProductRepository')
    def test_create_product_duplicate(self, mock_repo_class, db_session):
        """Test creating a product with duplicate name raises error."""
        mock_repo = Mock()
        existing_product = Product(id=1, name="Test Product", price=99.99, stock=5)
        mock_repo.get_by_name.return_value = existing_product

        service = ProductService(db_session)
        service.repository = mock_repo

        product_data = ProductCreate(name="Test Product", price=99.99, stock=5)

        with pytest.raises(ValueError, match="already exists"):
            service.create_product(product_data)

    @patch('app.repositories.ProductRepository')
    def test_get_all_products(self, mock_repo_class, db_session):
        """Test getting all products."""
        mock_repo = Mock()
        mock_repo.get_all.return_value = [
            Product(id=1, name="Product 1", price=10.0, stock=5),
            Product(id=2, name="Product 2", price=20.0, stock=3)
        ]

        service = ProductService(db_session)
        service.repository = mock_repo

        products = service.get_all_products()
        assert len(products) == 2

    @patch('app.repositories.ProductRepository')
    def test_update_stock(self, mock_repo_class, db_session):
        """Test updating stock."""
        mock_repo = Mock()
        mock_repo.update_stock.return_value = Product(id=1, name="Test", price=10.0, stock=15)

        service = ProductService(db_session)
        service.repository = mock_repo

        product = service.update_stock(1, 15)
        assert product is not None
        assert product.stock == 15


class TestCustomerService:
    """Test cases for CustomerService."""

    @patch('app.repositories.CustomerRepository')
    def test_create_customer_success(self, mock_repo_class, db_session):
        """Test creating a customer successfully."""
        mock_customer = Mock()
        mock_customer.id = 1
        mock_customer.full_name = "John Doe"
        mock_customer.email = "john@test.com"

        mock_repo = Mock()
        mock_repo.get_by_email.return_value = None
        mock_repo.create.return_value = mock_customer

        service = CustomerService(db_session)
        service.repository = mock_repo

        customer_data = CustomerCreate(
            full_name="John Doe",
            email="john@test.com",
            phone="123456789"
        )
        customer = service.create_customer(customer_data)

        assert customer is not None
        assert customer.full_name == "John Doe"

    @patch('app.repositories.CustomerRepository')
    def test_create_customer_duplicate_email(self, mock_repo_class, db_session):
        """Test creating a customer with duplicate email raises error."""
        mock_existing = Mock()
        mock_existing.id = 1
        mock_existing.email = "john@test.com"

        mock_repo = Mock()
        mock_repo.get_by_email.return_value = mock_existing

        service = CustomerService(db_session)
        service.repository = mock_repo

        customer_data = CustomerCreate(
            full_name="Jane Doe",
            email="john@test.com",
            phone="987654321"
        )

        with pytest.raises(ValueError, match="already exists"):
            service.create_customer(customer_data)




class TestOrderService:
    """Test cases for OrderService."""

    @patch('app.services.ProductService')
    @patch('app.repositories.OrderRepository')
    def test_create_order_success(self, mock_order_repo_class, mock_product_service_class, db_session):
        """Test creating an order successfully (stock decreased)."""
        # Mock ProductService
        mock_product_service = Mock()
        mock_product = Product(id=1, name="Test Product", stock=10)
        mock_product_service.get_product.return_value = mock_product

        # Mock ProductRepository (used inside OrderService)
        mock_product_repo = Mock()
        mock_product_repo.decrease_stock.return_value = Product(id=1, stock=7)

        # Mock OrderRepository
        mock_order_repo = Mock()
        mock_order_repo.create.return_value = Mock(id=1, customer_id=1, product_id=1, quantity=3)

        # Create service with mocked dependencies
        service = OrderService(db_session)
        service.product_service = mock_product_service
        service.product_repo = mock_product_repo
        service.repository = mock_order_repo

        order_data = OrderCreate(customer_id=1, product_id=1, quantity=3, order_date="2026-07-12")
        order = service.create_order(order_data)
        assert order.id == 1
        mock_product_repo.decrease_stock.assert_called_once_with(1, 3)

    @patch('app.services.ProductService')
    @patch('app.repositories.OrderRepository')
    def test_create_order_insufficient_stock(self, mock_order_repo_class, mock_product_service_class, db_session):
        """Test creating an order with insufficient stock raises error."""
        mock_product_service = Mock()
        mock_product = Product(id=1, name="Test Product", stock=2)
        mock_product_service.get_product.return_value = mock_product

        service = OrderService(db_session)
        service.product_service = mock_product_service

        order_data = OrderCreate(customer_id=1, product_id=1, quantity=5, order_date="2026-07-12")
        with pytest.raises(ValueError, match="Insufficient stock"):
            service.create_order(order_data)

    @patch('app.services.ProductService')
    @patch('app.repositories.OrderRepository')
    def test_cancel_order_success(self, mock_order_repo_class, mock_product_service_class, db_session):
        """Test cancelling an order (stock restored)."""
        # Mock OrderRepository
        mock_order_repo = Mock()
        mock_order = Mock()
        mock_order.id = 1
        mock_order.product_id = 1
        mock_order.quantity = 3
        mock_order_repo.get.return_value = mock_order

        # Mock ProductRepository
        mock_product_repo = Mock()
        mock_product_repo.increase_stock.return_value = Product(id=1, stock=10)

        # Mock ProductService
        mock_product_service = Mock()

        service = OrderService(db_session)
        service.repository = mock_order_repo
        service.product_repo = mock_product_repo
        service.product_service = mock_product_service

        result = service.cancel_order(1)
        assert result is True
        mock_product_repo.increase_stock.assert_called_once_with(1, 3)
        mock_order_repo.delete.assert_called_once_with(1)

    @patch('app.repositories.OrderRepository')
    def test_cancel_order_not_found(self, mock_order_repo_class, db_session):
        mock_order_repo = Mock()
        mock_order_repo.get.return_value = None
        service = OrderService(db_session)
        service.repository = mock_order_repo
        with pytest.raises(ValueError, match="not found"):
            service.cancel_order(1)