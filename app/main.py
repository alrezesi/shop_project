import logging
from fastapi import FastAPI, HTTPException, status
from app.models import Product, Customer, Order
import app.crud as crud

#  Logging Configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

#  FastAPI App
app = FastAPI(
    title="Simple Shop API",
    description="A simple CRUD API for managing products, customers, and orders.",
    version="1.0.0"
)


@app.get("/")
def read_root():
    return {"message": "Simple Shop API is running. Visit /docs for Swagger UI."}


# =========================================
#              PRODUCTS
# =========================================

@app.get("/products", response_model=list[Product])
def get_products():
    logger.info("GET /products called")
    return crud.get_products()


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int):
    logger.info(f"GET /products/{product_id}")
    try:
        product = crud.get_product(product_id)
        if product is None:
            raise HTTPException(status_code=404, detail=f"Product with ID {product_id} not found.")
        return product
    except ValueError as e:
        # Catch any unexpected ValueError from CRUD and re-raise as 404/400
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(product: Product):
    logger.info(f"POST /products with data: {product.dict()}")
    try:
        return crud.create_product(product.dict())
    except ValueError as e:
        logger.error(f"Error creating product: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/products/{product_id}", response_model=Product)
def update_product(product_id: int, product: Product):
    logger.info(f"PUT /products/{product_id}")
    try:
        return crud.update_product(product_id, product.dict())
    except ValueError as e:
        logger.error(f"Error updating product: {e}")
        raise HTTPException(status_code=404, detail=str(e))


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int):
    logger.info(f"DELETE /products/{product_id}")
    try:
        crud.delete_product(product_id)
    except ValueError as e:
        logger.error(f"Error deleting product: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    return


# =========================================
#              CUSTOMERS
# =========================================

@app.get("/customers", response_model=list[Customer])
def get_customers():
    logger.info("GET /customers called")
    return crud.get_customers()


@app.get("/customers/{customer_id}", response_model=Customer)
def get_customer(customer_id: int):
    logger.info(f"GET /customers/{customer_id}")
    customer = crud.get_customer(customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail=f"Customer with ID {customer_id} not found.")
    return customer


@app.post("/customers", response_model=Customer, status_code=status.HTTP_201_CREATED)
def create_customer(customer: Customer):
    logger.info(f"POST /customers with data: {customer.dict()}")
    try:
        return crud.create_customer(customer.dict())
    except ValueError as e:
        logger.error(f"Error creating customer: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/customers/{customer_id}", response_model=Customer)
def update_customer(customer_id: int, customer: Customer):
    logger.info(f"PUT /customers/{customer_id}")
    try:
        return crud.update_customer(customer_id, customer.dict())
    except ValueError as e:
        logger.error(f"Error updating customer: {e}")
        raise HTTPException(status_code=404, detail=str(e))


@app.delete("/customers/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(customer_id: int):
    logger.info(f"DELETE /customers/{customer_id}")
    try:
        crud.delete_customer(customer_id)
    except ValueError as e:
        logger.error(f"Error deleting customer: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    return


# =========================================
#               ORDERS
# =========================================

@app.get("/orders", response_model=list[Order])
def get_orders():
    logger.info("GET /orders called")
    return crud.get_orders()


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int):
    logger.info(f"GET /orders/{order_id}")
    order = crud.get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail=f"Order with ID {order_id} not found.")
    return order


@app.post("/orders", response_model=Order, status_code=status.HTTP_201_CREATED)
def create_order(order: Order):
    logger.info(f"POST /orders with data: {order.dict()}")
    try:
        return crud.create_order(order.dict())
    except ValueError as e:
        logger.error(f"Error creating order: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/orders/{order_id}", response_model=Order)
def update_order(order_id: int, order: Order):
    logger.info(f"PUT /orders/{order_id}")
    try:
        return crud.update_order(order_id, order.dict())
    except ValueError as e:
        logger.error(f"Error updating order: {e}")
        raise HTTPException(status_code=404, detail=str(e))


@app.delete("/orders/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(order_id: int):
    logger.info(f"DELETE /orders/{order_id}")
    try:
        crud.delete_order(order_id)
    except ValueError as e:
        logger.error(f"Error deleting order: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    return