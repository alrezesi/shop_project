"""
Generic Repository Base Class
Provides common CRUD operations for all models.
All specific repositories inherit from this class.
"""

from typing import Generic, TypeVar, Type, Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.database.base import Base

# Define a generic type variable that can represent any SQLAlchemy model
# This allows the repository to work with different model types
ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """
    Generic repository with standard CRUD methods.

    This class is designed to be inherited by specific repositories
    (e.g., ProductRepository, CustomerRepository) to avoid code duplication.

    Attributes:
        model: The SQLAlchemy model class (e.g., Product)
        db: SQLAlchemy session object for database operations
    """

    def __init__(self, model: Type[ModelType], db_session: Session):
        """
        Initialize the repository with a model class and a database session.

        Args:
            model: The SQLAlchemy model class (e.g., Product)
            db_session: SQLAlchemy session object (from get_db() dependency)
        """
        self.model = model
        self.db = db_session

    def get(self, id: int) -> Optional[ModelType]:
        """
        Retrieve a single record by its primary key (ID).

        Args:
            id: Primary key value of the record

        Returns:
            ModelType instance if found, otherwise None
        """
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        """
        Retrieve all records with optional pagination (offset/limit).

        Args:
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return

        Returns:
            List of ModelType instances
        """
        return self.db.query(self.model).offset(skip).limit(limit).all()

    def create(self, **kwargs) -> ModelType:
        """
        Create a new record in the database.

        Args:
            **kwargs: Field names and values for the new record (e.g., name="Laptop", price=1200)

        Returns:
            The newly created ModelType instance with generated fields (like ID) populated
        """
        # Instantiate the model with the provided keyword arguments
        instance = self.model(**kwargs)

        # Add the instance to the session and commit to save to database
        self.db.add(instance)
        self.db.commit()

        # Refresh the instance to get any auto-generated values (e.g., auto-increment ID)
        self.db.refresh(instance)

        return instance

    def update(self, id: int, **kwargs) -> Optional[ModelType]:
        """
        Update an existing record by its ID.

        Args:
            id: Primary key of the record to update
            **kwargs: Fields to update with new values

        Returns:
            Updated ModelType instance if found, otherwise None
        """
        # First, retrieve the record by ID
        instance = self.get(id)

        # If record doesn't exist, return None
        if not instance:
            return None

        # Update each provided field dynamically
        for key, value in kwargs.items():
            setattr(instance, key, value)

        # Commit the changes to the database
        self.db.commit()
        self.db.refresh(instance)  # Refresh to get the latest state from DB
        return instance

    def delete(self, id: int) -> bool:
        """
        Delete a record by its ID.

        Args:
            id: Primary key of the record to delete

        Returns:
            True if deletion was successful, False if record not found
        """
        # Retrieve the record first
        instance = self.get(id)

        # If not found, return False
        if not instance:
            return False

        # Delete the instance from the session and commit
        self.db.delete(instance)
        self.db.commit()
        return True

    def count(self) -> int:
        """
        Get the total number of records in the table.

        Returns:
            Integer count of all records in the table
        """
        return self.db.query(self.model).count()