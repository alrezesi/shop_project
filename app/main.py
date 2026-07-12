"""
Main FastAPI Application Entry Point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.endpoints import products, customers, orders
from app.core.config import settings

# Create FastAPI app instance
app = FastAPI(
    title="Shop Enterprise API",
    description="Enterprise version of the shop API with layered architecture.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS (optional, for frontend access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(products.router, prefix="/api/v1")
app.include_router(customers.router, prefix="/api/v1")
app.include_router(orders.router, prefix="/api/v1")


@app.get("/")
def read_root():
    """
    Health check endpoint.

    Returns:
        Welcome message
    """
    return {
        "message": "Shop Enterprise API is running.",
        "docs": "/docs",
        "api_prefix": "/api/v1",
        "debug": settings.DEBUG,
    }


@app.get("/health")
def health_check():
    """
    Health check endpoint for container orchestration.

    Returns:
        Status of the application
    """
    return {"status": "healthy"}