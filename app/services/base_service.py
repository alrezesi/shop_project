"""
Generic Service Base Class
Provides common business logic methods that delegate to repositories.
All specific services inherit from this class.
"""

from typing import Generic, TypeVar, Optional, List, Dict, Any
from app.repositories.base_repository import BaseRepository

# Define a generic type for repository
RepositoryType = TypeVar("RepositoryType", bound=BaseRepository)


class BaseService(Generic[RepositoryType]):
    """
    Generic service providing standard CRUD operations.
    Delegates all database operations to the injected repository.

    This class separates business logic from data access,
    making the code more maintainable and testable.
    """

    def __init__(self, repository: RepositoryType):
        """
        Initialize the service with a specific repository.

        Args:
            repository: An instance of a repository (e.g., ProductRepository)
        """
        self.repository = repository

    def get(self, id: int) -> Optional[Any]:
        """
        Retrieve a single record by its ID.

        Args:
            id: Primary key of the record

        Returns:
            The retrieved record or None
        """
        return self.repository.get(id)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Any]:
        """
        Retrieve all records with pagination.

        Args:
            skip: Number of records to skip
            limit: Max records to return

        Returns:
            List of records
        """
        return self.repository.get_all(skip=skip, limit=limit)

    def create(self, data: Dict[str, Any]) -> Any:
        """
        Create a new record.

        Args:
            data: Dictionary of field values

        Returns:
            The created record
        """
        return self.repository.create(**data)

    def update(self, id: int, data: Dict[str, Any]) -> Optional[Any]:
        """
        Update an existing record.

        Args:
            id: ID of the record to update
            data: Dictionary of fields to update

        Returns:
            Updated record or None
        """
        return self.repository.update(id, **data)

    def delete(self, id: int) -> bool:
        """
        Delete a record by ID.

        Args:
            id: ID of the record to delete

        Returns:
            True if successful, False otherwise
        """
        return self.repository.delete(id)

    def count(self) -> int:
        """
        Get total number of records.

        Returns:
            Total count of records
        """
        return self.repository.count()