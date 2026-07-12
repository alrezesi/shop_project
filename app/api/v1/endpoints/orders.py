"""
Order API Endpoints.
Provides CRUD operations with business logic:
- Stock is decreased when an order is placed.
- Stock is restored when an order is cancelled.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from datetime import date

from app.schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderResponse,
    OrderDateFilter,
)
from app.services.order_service import OrderService
from app.core.dependencies import get_order_service

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("/", response_model=List[OrderResponse])
def get_orders(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=200, description="Maximum records to return"),
    order_service: OrderService = Depends(get_order_service),
):
    """
    Retrieve all orders with pagination.

    Args:
        skip: Number of records to skip
        limit: Maximum records to return
        order_service: Injected OrderService

    Returns:
        List of orders
    """
    orders = order_service.get_all_orders(skip=skip, limit=limit)
    return orders


@router.get("/filter", response_model=dict)
def filter_orders(
    start_date: Optional[date] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="End date (YYYY-MM-DD)"),
    customer_id: Optional[int] = Query(None, description="Filter by customer ID"),
    product_id: Optional[int] = Query(None, description="Filter by product ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    order_service: OrderService = Depends(get_order_service),
):
    """
    Filter orders by date range, customer, or product with pagination.

    Query Parameters:
        - start_date: Filter orders from this date (inclusive)
        - end_date: Filter orders up to this date (inclusive)
        - customer_id: Filter by customer ID
        - product_id: Filter by product ID
        - page: Page number
        - page_size: Items per page

    Returns:
        Paginated response with items, total count, and pagination metadata
    """
    filters = OrderDateFilter(
        start_date=start_date,
        end_date=end_date,
        customer_id=customer_id,
        product_id=product_id,
        page=page,
        page_size=page_size,
    )

    result = order_service.filter_orders(filters)
    result["items"] = [OrderResponse.model_validate(item) for item in result["items"]]
    return result


@router.get("/customer/{customer_id}", response_model=List[OrderResponse])
def get_orders_by_customer(
    customer_id: int,
    order_service: OrderService = Depends(get_order_service),
):
    """
    Retrieve all orders placed by a specific customer.

    Args:
        customer_id: Customer ID
        order_service: Injected OrderService

    Returns:
        List of orders for the customer
    """
    orders = order_service.get_orders_by_customer(customer_id)
    return orders


@router.get("/product/{product_id}", response_model=List[OrderResponse])
def get_orders_by_product(
    product_id: int,
    order_service: OrderService = Depends(get_order_service),
):
    """
    Retrieve all orders containing a specific product.

    Args:
        product_id: Product ID
        order_service: Injected OrderService

    Returns:
        List of orders with the product
    """
    orders = order_service.get_orders_by_product(product_id)
    return orders


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    order_service: OrderService = Depends(get_order_service),
):
    """
    Retrieve a single order by ID.

    Args:
        order_id: Order ID
        order_service: Injected OrderService

    Returns:
        Order details

    Raises:
        HTTPException 404: If order not found
    """
    order = order_service.get_order(order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID {order_id} not found"
        )
    return order


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    order_service: OrderService = Depends(get_order_service),
):
    """
    Place a new order.

    This endpoint implements the core business logic:
    1. Validates that the product exists and has sufficient stock.
    2. Decreases the product stock by the ordered quantity.
    3. Creates the order record.

    Args:
        order_data: Validated order creation data
        order_service: Injected OrderService

    Returns:
        The created order

    Raises:
        HTTPException 400: If product not found or insufficient stock
        HTTPException 404: If product not found
    """
    try:
        order = order_service.create_order(order_data)
        return order
    except ValueError as e:
        # Catch business logic errors (insufficient stock, product not found)
        if "not found" in str(e):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(e)
            )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{order_id}/cancel", status_code=status.HTTP_200_OK)
def cancel_order(
    order_id: int,
    order_service: OrderService = Depends(get_order_service),
):
    """
    Cancel an existing order.

    This endpoint implements the reverse business logic:
    1. Finds the order.
    2. Restores the product stock by the ordered quantity.
    3. Deletes the order record.

    Args:
        order_id: ID of the order to cancel
        order_service: Injected OrderService

    Returns:
        Success message

    Raises:
        HTTPException 404: If order not found
    """
    try:
        order_service.cancel_order(order_id)
        return {"message": f"Order {order_id} cancelled successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(
    order_id: int,
    order_service: OrderService = Depends(get_order_service),
):
    """
    Delete an order by ID (without restoring stock).

    Note: This is a hard delete. For business applications,
    consider using a soft delete or status field instead.

    Args:
        order_id: ID of the order to delete
        order_service: Injected OrderService

    Raises:
        HTTPException 404: If order not found
    """
    deleted = order_service.delete(order_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with ID {order_id} not found"
        )
    return  # No content