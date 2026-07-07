from fastapi import FastAPI, HTTPException, status
from app.models import Product, Customer, Order
import app.crud as crud

#  Initialize FastAPI app with metadata
app = FastAPI(
    title="Simple Shop API",
    description="A simple CRUD API for managing products, customers, and orders.",
    version="1.0.0"
)


#  Root Endpoint
@app.get("/")
def read_root():
    """Health check endpoint."""
    return {"message": "Simple Shop API is running. Visit /docs for Swagger UI."}


# =========================================
#              PRODUCTS
# =========================================

@app.get("/products", response_model=list[Product])
def get_products():
    """Retrieve all products."""
    products = crud.get_products()
    return products


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int):
    """Retrieve a single product by its ID."""
    product = crud.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"Product with ID {product_id} not found.")
    return product


@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(product: Product):
    """
    Create a new product.
    The ID must be provided (matching the CSV structure).
    """
    created = crud.create_product(product.dict())
    if created is None:
        raise HTTPException(
            status_code=400,
            detail="Failed to create product. ID might already exist or data is invalid."
        )
    return created


@app.put("/products/{product_id}", response_model=Product)
def update_product(product_id: int, product: Product):
    """
    Update an existing product completely.
    """
    updated = crud.update_product(product_id, product.dict())
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Product with ID {product_id} not found.")
    return updated


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int):
    """
    Delete a product by its ID.
    Returns 204 No Content on success.
    """
    success = crud.delete_product(product_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Product with ID {product_id} not found.")
    return  # No content


# =========================================
#              CUSTOMERS
# =========================================

@app.get("/customers", response_model=list[Customer])
def get_customers():
    """Retrieve all customers."""
    customers = crud.get_customers()
    return customers


@app.get("/customers/{customer_id}", response_model=Customer)
def get_customer(customer_id: int):
    """Retrieve a single customer by ID."""
    customer = crud.get_customer(customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail=f"Customer with ID {customer_id} not found.")
    return customer


@app.post("/customers", response_model=Customer, status_code=status.HTTP_201_CREATED)
def create_customer(customer: Customer):
    """Create a new customer."""
    created = crud.create_customer(customer.dict())
    if created is None:
        raise HTTPException(
            status_code=400,
            detail="Failed to create customer. ID might already exist or email is duplicate."
        )
    return created


@app.put("/customers/{customer_id}", response_model=Customer)
def update_customer(customer_id: int, customer: Customer):
    """Update an existing customer."""
    updated = crud.update_customer(customer_id, customer.dict())
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Customer with ID {customer_id} not found.")
    return updated


@app.delete("/customers/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(customer_id: int):
    """Delete a customer by ID."""
    success = crud.delete_customer(customer_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Customer with ID {customer_id} not found.")
    return


# =========================================
#               ORDERS
# =========================================

@app.get("/orders", response_model=list[Order])
def get_orders():
    """Retrieve all orders."""
    orders = crud.get_orders()
    return orders


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int):
    """Retrieve a single order by ID."""
    order = crud.get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail=f"Order with ID {order_id} not found.")
    return order


@app.post("/orders", response_model=Order, status_code=status.HTTP_201_CREATED)
def create_order(order: Order):
    """Create a new order."""
    created = crud.create_order(order.dict())
    if created is None:
        raise HTTPException(
            status_code=400,
            detail="Failed to create order. ID might already exist or foreign key constraint failed."
        )
    return created


@app.put("/orders/{order_id}", response_model=Order)
def update_order(order_id: int, order: Order):
    """Update an existing order."""
    updated = crud.update_order(order_id, order.dict())
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Order with ID {order_id} not found.")
    return updated


@app.delete("/orders/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(order_id: int):
    """Delete an order by ID."""
    success = crud.delete_order(order_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Order with ID {order_id} not found.")
    return