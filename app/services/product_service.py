"""
Product Service - Business logic for Product operations.
Handles CRUD, search with filters, sorting, pagination, and stock management.
"""

from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.services.base_service import BaseService
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate, ProductFilterParams
from app.models_sqlalchemy.product import Product


class ProductService(BaseService[ProductRepository]):
    """
    Service layer for Product operations.
    Contains business logic for product management and inventory control.
    """

    def __init__(self, db_session: Session):
        """
        Initialize the ProductService with a database session.

        Args:
            db_session: SQLAlchemy session (from FastAPI dependency)
        """
        repository = ProductRepository(db_session)
        super().__init__(repository)

    def create_product(self, product_data: ProductCreate) -> Product:
        """
        Create a new product.
        Validates data and delegates to repository.

        Args:
            product_data: Validated Pydantic schema for product creation

        Returns:
            The created Product ORM object

        Raises:
            ValueError: If a product with the same name already exists
        """
        # Check if a product with the same name already exists
        existing = self.repository.get_by_name(product_data.name)
        if existing:
            raise ValueError(f"Product with name '{product_data.name}' already exists")

        # Convert Pydantic schema to dictionary and create
        return self.repository.create(**product_data.model_dump())

    def update_product(self, product_id: int, product_data: ProductUpdate) -> Optional[Product]:
        """
        Update an existing product.
        Only updates fields that are provided (partial update).

        Args:
            product_id: ID of the product to update
            product_data: Validated Pydantic schema with fields to update

        Returns:
            Updated Product ORM object or None if not found
        """
        # Check if the product exists
        existing = self.repository.get(product_id)
        if not existing:
            return None

        # Filter out None values to perform a partial update
        update_data = {k: v for k, v in product_data.model_dump().items() if v is not None}
        if not update_data:
            return existing  # No fields to update

        return self.repository.update(product_id, **update_data)

    def delete_product(self, product_id: int) -> bool:
        """
        Delete a product by ID.

        Args:
            product_id: ID of the product to delete

        Returns:
            True if successfully deleted, False if not found
        """
        return self.repository.delete(product_id)

    def get_product(self, product_id: int) -> Optional[Product]:
        """
        Retrieve a product by ID.

        Args:
            product_id: Product ID

        Returns:
            Product ORM object or None
        """
        return self.repository.get(product_id)

    def get_all_products(self, skip: int = 0, limit: int = 100) -> List[Product]:
        """
        Retrieve all products with pagination.

        Args:
            skip: Number of records to skip
            limit: Max records to return

        Returns:
            List of Product objects
        """
        return self.repository.get_all(skip=skip, limit=limit)

    def search_products(self, filters: ProductFilterParams) -> Dict[str, Any]:
        """
        Advanced product search with filtering, sorting, and pagination.

        This method implements the following features:
        - Filter by name (partial match, case-insensitive)
        - Filter by price range (min_price, max_price)
        - Sort by any field (e.g., 'price', 'name', 'id')
        - Pagination (page, page_size)

        Args:
            filters: Pydantic schema containing all search parameters

        Returns:
            Dictionary containing:
                - 'items': List of products matching the criteria
                - 'total': Total number of matching products
                - 'page': Current page
                - 'page_size': Items per page
                - 'pages': Total number of pages
        """
        # Start with the base query (using the repository's session)
        query = self.repository.db.query(self.repository.model)

        # 1. Apply filters
        if filters.name:
            query = query.filter(self.repository.model.name.ilike(f"%{filters.name}%"))
        if filters.min_price is not None:
            query = query.filter(self.repository.model.price >= filters.min_price)
        if filters.max_price is not None:
            query = query.filter(self.repository.model.price <= filters.max_price)

        # 2. Count total before pagination
        total = query.count()

        # 3. Apply sorting
        sort_field = getattr(self.repository.model, filters.sort_by, self.repository.model.id)
        if filters.order == "desc":
            query = query.order_by(sort_field.desc())
        else:
            query = query.order_by(sort_field.asc())

        # 4. Apply pagination
        page = filters.page or 1
        page_size = filters.page_size or 10
        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        # 5. Return paginated response
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size if total > 0 else 0,
        }

    def update_stock(self, product_id: int, new_stock: int) -> Optional[Product]:
        """
        Manually update product stock.

        Args:
            product_id: ID of the product
            new_stock: New stock quantity

        Returns:
            Updated Product or None
        """
        return self.repository.update_stock(product_id, new_stock)

    def check_availability(self, product_id: int, quantity: int) -> bool:
        """
        Check if a product has sufficient stock for a given quantity.

        Args:
            product_id: ID of the product
            quantity: Requested quantity

        Returns:
            True if stock is sufficient, False otherwise
        """
        product = self.repository.get(product_id)
        if not product:
            return False
        return product.stock >= quantity