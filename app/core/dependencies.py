"""
Dependency Injection Container for the application.
Provides database sessions and service instances to API endpoints.
"""

from typing import Generator
from fastapi import Depends
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.services import (
    ProductService,
    CustomerService,
    OrderService,
)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency that provides a database session.
    Ensures the session is closed after the request is completed.

    Yields:
        Session: SQLAlchemy database session

    Usage:
        @app.get("/products")
        def get_products(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    """
    Dependency that provides a ProductService instance.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        ProductService: Service for product operations
    """
    return ProductService(db)


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    """
    Dependency that provides a CustomerService instance.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        CustomerService: Service for customer operations
    """
    return CustomerService(db)


def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    """
    Dependency that provides an OrderService instance.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        OrderService: Service for order operations
    """
    return OrderService(db)