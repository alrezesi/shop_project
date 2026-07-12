# app/repositories/product_repository.py

"""
Product Repository - Custom methods for Product model operations.
Extends the generic BaseRepository with product-specific queries.
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models_sqlalchemy.product import Product
from app.repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository[Product]):
    """
    Repository for handling Product-related database operations.

    This repository extends BaseRepository with additional methods
    specific to the Product model, such as searching by price range,
    name, stock availability, and stock management.
    """

    def __init__(self, db_session: Session):
        """
        Initialize the ProductRepository with a database session.

        Args:
            db_session: SQLAlchemy session (from FastAPI dependency)
        """
        super().__init__(Product, db_session)

    def get_by_name(self, name: str) -> Optional[Product]:
        """
        Retrieve a product by its exact name (case-sensitive).

        Args:
            name: The exact product name to search for

        Returns:
            Product instance if found, otherwise None
        """
        return self.db.query(Product).filter(Product.name == name).first()

    def get_by_price_range(self, min_price: float, max_price: float) -> List[Product]:
        """
        Retrieve products with price between min_price and max_price (inclusive).

        Args:
            min_price: Minimum price value (inclusive)
            max_price: Maximum price value (inclusive)

        Returns:
            List of products that fall within the price range
        """
        return self.db.query(Product).filter(
            Product.price >= min_price,
            Product.price <= max_price
        ).all()

    def get_in_stock(self) -> List[Product]:
        """
        Retrieve all products that have stock greater than zero.

        Returns:
            List of available products (stock > 0)
        """
        return self.db.query(Product).filter(Product.stock > 0).all()

    def update_stock(self, product_id: int, new_stock: int) -> Optional[Product]:
        """
        Update the stock quantity for a specific product.

        Args:
            product_id: ID of the product to update
            new_stock: New stock quantity value

        Returns:
            Updated Product instance if found, otherwise None
        """
        return self.update(product_id, stock=new_stock)

    def decrease_stock(self, product_id: int, quantity: int) -> Optional[Product]:
        """
        Decrease product stock by a specified quantity.
        This method is used when an order is placed.

        Args:
            product_id: ID of the product
            quantity: Number of units to decrease

        Returns:
            Updated Product instance if successful and stock is sufficient,
            otherwise None (if product not found or insufficient stock)
        """
        # First, retrieve the product
        product = self.get(product_id)
        if not product:
            return None

        # Check if there is enough stock to fulfill the order
        if product.stock < quantity:
            return None

        # If sufficient stock, decrease by the given quantity
        return self.update(product_id, stock=product.stock - quantity)

    def increase_stock(self, product_id: int, quantity: int) -> Optional[Product]:
        """
        Increase product stock by a specified quantity.
        This method is used when an order is cancelled.

        Args:
            product_id: ID of the product
            quantity: Number of units to increase

        Returns:
            Updated Product instance if found, otherwise None
        """
        # Retrieve the product
        product = self.get(product_id)
        if not product:
            return None

        # Increase stock by the given quantity
        return self.update(product_id, stock=product.stock + quantity)