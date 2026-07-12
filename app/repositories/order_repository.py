# app/repositories/order_repository.py

"""
Order Repository - Custom methods for Order model operations.
Extends BaseRepository with order-specific queries for customers, products, and dates.
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models_sqlalchemy.order import Order
from app.repositories.base_repository import BaseRepository


class OrderRepository(BaseRepository[Order]):
    """
    Repository for handling Order-related database operations.

    Provides filtering methods for customer orders, product orders,
    and date range queries for reporting or analysis.
    """

    def __init__(self, db_session: Session):
        """
        Initialize the OrderRepository with a database session.

        Args:
            db_session: SQLAlchemy session (from FastAPI dependency)
        """
        super().__init__(Order, db_session)

    def get_by_customer(self, customer_id: int) -> List[Order]:
        """
        Retrieve all orders placed by a specific customer.

        Args:
            customer_id: ID of the customer

        Returns:
            List of orders for the given customer
        """
        return self.db.query(Order).filter(Order.customer_id == customer_id).all()

    def get_by_product(self, product_id: int) -> List[Order]:
        """
        Retrieve all orders that contain a specific product.

        Args:
            product_id: ID of the product

        Returns:
            List of orders that include the given product
        """
        return self.db.query(Order).filter(Order.product_id == product_id).all()

    def get_by_date_range(self, start_date: str, end_date: str) -> List[Order]:
        """
        Retrieve orders placed within a specific date range (inclusive).

        Args:
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format

        Returns:
            List of orders with order_date between start_date and end_date
        """
        return self.db.query(Order).filter(
            Order.order_date >= start_date,
            Order.order_date <= end_date
        ).all()