"""
Product API Endpoints.
Provides CRUD operations, search, filtering, sorting, and pagination for products.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductFilterParams,
)
from app.services.product_service import ProductService
from app.core.dependencies import get_product_service

# Create a router with a prefix and tags for better organization in Swagger
router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/", response_model=List[ProductResponse])
def get_products(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=200, description="Maximum records to return"),
    product_service: ProductService = Depends(get_product_service),
):
    """
    Retrieve all products with pagination.

    Args:
        skip: Number of records to skip (for pagination)
        limit: Maximum number of records to return
        product_service: Injected ProductService

    Returns:
        List of products
    """
    products = product_service.get_all_products(skip=skip, limit=limit)
    return products


@router.get("/search", response_model=dict)
def search_products(
    name: Optional[str] = Query(None, description="Filter by product name (partial match)"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price filter"),
    sort_by: str = Query("id", description="Field to sort by (e.g., 'price', 'name', 'id')"),
    order: str = Query("asc", regex="^(asc|desc)$", description="Sort order: 'asc' or 'desc'"),
    page: int = Query(1, ge=1, description="Page number (starts from 1)"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    product_service: ProductService = Depends(get_product_service),
):
    """
    Advanced product search with filtering, sorting, and pagination.

    Query Parameters:
        - name: Partial name search (case-insensitive)
        - min_price: Minimum price (inclusive)
        - max_price: Maximum price (inclusive)
        - sort_by: Field to sort by (id, name, price)
        - order: asc or desc
        - page: Page number
        - page_size: Items per page

    Returns:
        Paginated response with items, total count, and pagination metadata
    """
    # Build filter parameters from query string
    filters = ProductFilterParams(
        name=name,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        order=order,
        page=page,
        page_size=page_size,
    )

    result = product_service.search_products(filters)

    # Convert ORM objects to Pydantic schemas
    result["items"] = [ProductResponse.model_validate(item) for item in result["items"]]
    return result


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    product_service: ProductService = Depends(get_product_service),
):
    """
    Retrieve a single product by its ID.

    Args:
        product_id: ID of the product to retrieve
        product_service: Injected ProductService

    Returns:
        Product details

    Raises:
        HTTPException 404: If product not found
    """
    product = product_service.get_product(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found"
        )
    return product


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    product_data: ProductCreate,
    product_service: ProductService = Depends(get_product_service),
):
    """
    Create a new product.

    Args:
        product_data: Validated product creation data
        product_service: Injected ProductService

    Returns:
        The created product

    Raises:
        HTTPException 400: If a product with the same name already exists
    """
    try:
        product = product_service.create_product(product_data)
        return product
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    product_service: ProductService = Depends(get_product_service),
):
    """
    Update an existing product (partial update).

    Args:
        product_id: ID of the product to update
        product_data: Fields to update
        product_service: Injected ProductService

    Returns:
        The updated product

    Raises:
        HTTPException 404: If product not found
    """
    product = product_service.update_product(product_id, product_data)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found"
        )
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    product_service: ProductService = Depends(get_product_service),
):
    """
    Delete a product by its ID.

    Args:
        product_id: ID of the product to delete
        product_service: Injected ProductService

    Raises:
        HTTPException 404: If product not found
    """
    deleted = product_service.delete_product(product_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with ID {product_id} not found"
        )
    return  # No content