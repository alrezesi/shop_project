"""
Product SQLAlchemy Model.
Defines the product table structure with auto-incrementing ID.
"""

from sqlalchemy import Column, Integer, String, Float
from app.database.base import Base


class Product(Base):
    """
    Product model representing products table.
    """
    __tablename__ = "products"

    # Primary key with auto-increment (handled by database)
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Product details
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    stock = Column(Integer, nullable=False)