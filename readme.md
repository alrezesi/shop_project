# Shop Enterprise API

A robust, production-ready RESTful API for managing products, customers, and orders. Built with **FastAPI**, **SQLAlchemy 2**, and **SQLite**, following a clean layered architecture.

## Features

- ✅ **Layered Architecture**: API → Service → Repository → Database
- ✅ **Full CRUD Operations**: Products, Customers, Orders
- ✅ **Business Logic**: Stock management (decrease on order, restore on cancel)
- ✅ **Advanced Search**: Filtering, sorting, and pagination
- ✅ **Validation**: Pydantic v2 schemas
- ✅ **Database**: SQLAlchemy 2 ORM with Alembic migrations
- ✅ **Testing**: 38+ tests with 98%+ coverage (Unit + Integration)
- ✅ **Docker**: Containerized with Docker Compose
- ✅ **Error Handling**: Comprehensive with proper HTTP status codes
- ✅ **Type Hints**: Full type annotations
- ✅ **Logging**: Built-in logging for debugging

## Tech Stack

| Technology | Purpose |
|------------|---------|
| **FastAPI** | Web framework |
| **SQLAlchemy 2** | ORM |
| **Alembic** | Database migrations |
| **Pydantic v2** | Data validation |
| **SQLite** | Database (can be swapped) |
| **Pytest** | Testing |
| **Docker** | Containerization |
| **Uvicorn** | ASGI server |

## Architecture

```text
app/
├── api/                     # API Layer (Endpoints)
│   └── v1/
│       └── endpoints/
├── services/                # Business Logic Layer
├── repositories/            # Data Access Layer
├── models/                  # SQLAlchemy Models
├── schemas/                 # Pydantic Schemas
├── database/                # Database Configuration
└── core/                    # Core Utilities (config, dependencies, exceptions)
```