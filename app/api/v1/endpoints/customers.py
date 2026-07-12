"""
Customer API Endpoints.
Provides CRUD operations and search capabilities for customers.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.schemas.customer import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse,
    CustomerSearchParams,
)
from app.services.customer_service import CustomerService
from app.core.dependencies import get_customer_service

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/", response_model=List[CustomerResponse])
def get_customers(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=200, description="Maximum records to return"),
    customer_service: CustomerService = Depends(get_customer_service),
):
    """
    Retrieve all customers with pagination.

    Args:
        skip: Number of records to skip
        limit: Maximum records to return
        customer_service: Injected CustomerService

    Returns:
        List of customers
    """
    customers = customer_service.get_all_customers(skip=skip, limit=limit)
    return customers


@router.get("/search", response_model=dict)
def search_customers(
    name: Optional[str] = Query(None, description="Search by partial name"),
    email: Optional[str] = Query(None, description="Search by exact email"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    customer_service: CustomerService = Depends(get_customer_service),
):
    """
    Search for customers by name or email with pagination.

    Query Parameters:
        - name: Partial name search (case-insensitive)
        - email: Exact email search
        - page: Page number
        - page_size: Items per page

    Returns:
        Paginated response with items, total count, and pagination metadata
    """
    search_params = CustomerSearchParams(
        name=name,
        email=email,
        page=page,
        page_size=page_size,
    )

    result = customer_service.search_customers(search_params)
    result["items"] = [CustomerResponse.model_validate(item) for item in result["items"]]
    return result


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    customer_service: CustomerService = Depends(get_customer_service),
):
    """
    Retrieve a single customer by ID.

    Args:
        customer_id: Customer ID
        customer_service: Injected CustomerService

    Returns:
        Customer details

    Raises:
        HTTPException 404: If customer not found
    """
    customer = customer_service.get_customer(customer_id)
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    return customer


@router.post("/", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(
    customer_data: CustomerCreate,
    customer_service: CustomerService = Depends(get_customer_service),
):
    """
    Create a new customer.

    Args:
        customer_data: Validated customer creation data
        customer_service: Injected CustomerService

    Returns:
        The created customer

    Raises:
        HTTPException 400: If email already exists
    """
    try:
        customer = customer_service.create_customer(customer_data)
        return customer
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    customer_service: CustomerService = Depends(get_customer_service),
):
    """
    Update an existing customer (partial update).

    Args:
        customer_id: Customer ID
        customer_data: Fields to update
        customer_service: Injected CustomerService

    Returns:
        The updated customer

    Raises:
        HTTPException 404: If customer not found
        HTTPException 400: If email is already used by another customer
    """
    try:
        customer = customer_service.update_customer(customer_id, customer_data)
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {customer_id} not found"
            )
        return customer
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(
    customer_id: int,
    customer_service: CustomerService = Depends(get_customer_service),
):
    """
    Delete a customer by ID.

    Args:
        customer_id: Customer ID
        customer_service: Injected CustomerService

    Raises:
        HTTPException 404: If customer not found
    """
    deleted = customer_service.delete_customer(customer_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID {customer_id} not found"
        )
    return  # No content