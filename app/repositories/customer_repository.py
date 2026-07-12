# app/repositories/customer_repository.py

"""
Customer Repository - Custom methods for Customer model operations.
Extends BaseRepository with customer-specific search and filter capabilities.
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models_sqlalchemy.customer import Customer
from app.repositories.base_repository import BaseRepository


class CustomerRepository(BaseRepository[Customer]):
    """
    Repository for handling Customer-related database operations.

    Provides custom search methods like email lookup, name search,
    and domain-based email filtering.
    """

    def __init__(self, db_session: Session):
        """
        Initialize the CustomerRepository with a database session.

        Args:
            db_session: SQLAlchemy session (from FastAPI dependency)
        """
        super().__init__(Customer, db_session)

    def get_by_email(self, email: str) -> Optional[Customer]:
        """
        Retrieve a customer by their exact email address.
        Uses the unique email constraint for fast lookup.

        Args:
            email: The exact email address to search for

        Returns:
            Customer instance if found, otherwise None
        """
        return self.db.query(Customer).filter(Customer.email == email).first()

    def search_by_name(self, search_term: str) -> List[Customer]:
        """
        Search for customers by partial name (case-insensitive).
        Uses ILIKE for case-insensitive pattern matching.

        Args:
            search_term: Full or partial name to search for
                         (e.g., "John" will match "John Doe", "Jonathan")

        Returns:
            List of customers whose full_name contains the search term
        """
        return self.db.query(Customer).filter(
            Customer.full_name.ilike(f"%{search_term}%")
        ).all()

    def search_by_email_domain(self, domain: str) -> List[Customer]:
        """
        Search for customers by email domain (e.g., 'example.com').
        Useful for filtering users from a specific organization.

        Args:
            domain: Email domain to filter by (without '@', e.g., 'gmail.com')

        Returns:
            List of customers with emails ending with the specified domain
        """
        return self.db.query(Customer).filter(
            Customer.email.ilike(f"%@{domain}")
        ).all()