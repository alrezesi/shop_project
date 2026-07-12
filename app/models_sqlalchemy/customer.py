"""
Customer SQLAlchemy Model.
Defines the customer table structure with auto-incrementing ID.
"""

from sqlalchemy import Column, Integer, String
from app.database.base import Base


class Customer(Base):
    """
    Customer model representing customers table.
    """
    __tablename__ = "customers"

    # Primary key with auto-increment (handled by database)
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    # Customer personal information
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    phone = Column(String, nullable=True)