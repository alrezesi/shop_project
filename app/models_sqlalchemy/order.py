"""
Order SQLAlchemy Model.
Defines the order table structure with auto-incrementing ID and foreign key relationships.
"""

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database.base import Base


class Order(Base):
    """
    Order model representing orders table.
    """
    __tablename__ = "orders"

    # Primary key with auto-increment (handled by database)
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Foreign key relationships
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)

    # Order details
    quantity = Column(Integer, nullable=False)
    order_date = Column(String, nullable=False)  # ISO format: YYYY-MM-DD

    # ORM Relationships (for easy access to related objects)
    customer = relationship("Customer", backref="orders")
    product = relationship("Product", backref="orders")