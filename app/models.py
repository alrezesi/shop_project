from datetime import date
from pydantic import BaseModel


#  Product Schema
class Product(BaseModel):
    """
    Pydantic schema for a Product.
    Used for both request validation and response serialization.
    """
    id: int
    name: str
    price: float
    stock: int


#  Customer Schema 
class Customer(BaseModel):
    """
    Pydantic schema for a Customer.python -c "from app.models import Product; p=Product(id=1, name='test', price=10.5, stock=5); print(p)"
    """
    id: int
    full_name: str
    email: str
    phone: str


#  Order Schema
class Order(BaseModel):
    """
    Pydantic schema for an Order.
    """
    id: int
    customer_id: int
    product_id: int
    quantity: int
    order_date: date   # Pydantic will automatically parse 'YYYY-MM-DD' strings to date objects


#  Optional: Schemas for Creating (without ID)
# In a real-world scenario, we might want to create items without providing an ID
# (auto-increment in DB). We can add these for better practices later.
# But for now, to keep it simple and match the CSV, we include ID in all schemas.