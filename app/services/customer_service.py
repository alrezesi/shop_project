"""
Customer Service - Business logic for Customer operations.
Handles CRUD and search capabilities for customers.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.services.base_service import BaseService
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer import CustomerCreate, CustomerUpdate, CustomerSearchParams
from app.models_sqlalchemy.customer import Customer


class CustomerService(BaseService[CustomerRepository]):
    """
    Service layer for Customer operations.
    Contains business logic for customer management and search.
    """

    def __init__(self, db_session: Session):
        """
        Initialize the CustomerService with a database session.

        Args:
            db_session: SQLAlchemy session (from FastAPI dependency)
        """
        repository = CustomerRepository(db_session)
        super().__init__(repository)

    def create_customer(self, customer_data: CustomerCreate) -> Customer:
        """
        Create a new customer.

        Args:
            customer_data: Validated Pydantic schema for customer creation

        Returns:
            The created Customer ORM object

        Raises:
            ValueError: If a customer with the same email already exists
        """
        # Check if email already exists (unique constraint)
        existing = self.repository.get_by_email(customer_data.email)
        if existing:
            raise ValueError(f"Customer with email '{customer_data.email}' already exists")

        return self.repository.create(**customer_data.model_dump())

    def update_customer(self, customer_id: int, customer_data: CustomerUpdate) -> Optional[Customer]:
        """
        Update an existing customer.

        Args:
            customer_id: ID of the customer to update
            customer_data: Validated Pydantic schema with fields to update

        Returns:
            Updated Customer ORM object or None if not found

        Raises:
            ValueError: If the new email is already used by another customer
        """
        existing = self.repository.get(customer_id)
        if not existing:
            return None

        # Filter out None values
        update_data = {k: v for k, v in customer_data.model_dump().items() if v is not None}
        if not update_data:
            return existing

        # If email is being updated, check if it's already taken by another customer
        if "email" in update_data:
            email_exists = self.repository.get_by_email(update_data["email"])
            if email_exists and email_exists.id != customer_id:
                raise ValueError(f"Email '{update_data['email']}' is already used by another customer")

        return self.repository.update(customer_id, **update_data)

    def delete_customer(self, customer_id: int) -> bool:
        """
        Delete a customer by ID.

        Args:
            customer_id: ID of the customer to delete

        Returns:
            True if successful, False otherwise
        """
        return self.repository.delete(customer_id)

    def get_customer(self, customer_id: int) -> Optional[Customer]:
        """
        Retrieve a customer by ID.

        Args:
            customer_id: Customer ID

        Returns:
            Customer ORM object or None
        """
        return self.repository.get(customer_id)

    def get_all_customers(self, skip: int = 0, limit: int = 100) -> List[Customer]:
        """
        Retrieve all customers with pagination.

        Args:
            skip: Number of records to skip
            limit: Max records to return

        Returns:
            List of Customer objects
        """
        return self.repository.get_all(skip=skip, limit=limit)

    def search_customers(self, search_params: CustomerSearchParams) -> Dict[str, Any]:
        """
        Search for customers by name or email with pagination.

        Args:
            search_params: Pydantic schema with search criteria

        Returns:
            Dictionary containing:
                - 'items': List of matching customers
                - 'total': Total number of matches
                - 'page': Current page
                - 'page_size': Items per page
                - 'pages': Total number of pages
        """
        query = self.repository.db.query(self.repository.model)

        # Apply filters
        if search_params.name:
            # Partial search on full_name
            query = query.filter(self.repository.model.full_name.ilike(f"%{search_params.name}%"))
        if search_params.email:
            # Exact email search
            query = query.filter(self.repository.model.email == search_params.email)

        # Count total
        total = query.count()

        # Pagination
        page = search_params.page or 1
        page_size = search_params.page_size or 10
        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size if total > 0 else 0,
        }

    def get_customer_by_email(self, email: str) -> Optional[Customer]:
        """
        Retrieve a customer by exact email.

        Args:
            email: Customer's email address

        Returns:
            Customer ORM object or None
        """
        return self.repository.get_by_email(email)