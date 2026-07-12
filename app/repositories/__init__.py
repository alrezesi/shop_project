
"""
Repository Layer - Export all repository classes for easy import.
This allows importing from 'app.repositories' instead of specific files.
"""

from app.repositories.base_repository import BaseRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository

# Define what is available when doing 'from app.repositories import *'
__all__ = [
    "BaseRepository",
    "ProductRepository",
    "CustomerRepository",
    "OrderRepository",
]