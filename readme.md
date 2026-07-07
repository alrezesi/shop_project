# Simple Shop API

A lightweight RESTful API built with **FastAPI** and **Python** for managing products, customers, and orders.  
This project is fully modular, includes unit/integration tests, reads initial data from CSV files using **Pandas**, and stores everything in an **SQLite** database.

## Features

- **Full CRUD** operations for Products, Customers, and Orders.
- **Data seeding** from CSV files using Pandas.
- **SQLite** database with foreign key constraints.
- **Pydantic v2** models for request validation and response serialization.
- **Modular architecture** (separated models, database, CRUD, and API layers).
- **Comprehensive tests** with Pytest (unit + integration).
- **Built‑in logging** and **exception handling** with automatic rollback.
- **Auto‑generated API docs** (Swagger UI & ReDoc).

## Tech Stack

| Tool / Library | Purpose |
|----------------|---------|
| [FastAPI](https://fastapi.tiangolo.com/) | Web framework for building APIs |
| [SQLite3](https://docs.python.org/3/library/sqlite3.html) | Embedded database engine |
| [Pandas](https://pandas.pydata.org/) | Data loading from CSV files |
| [Pydantic](https://docs.pydantic.dev/) | Data validation & serialization |
| [Pytest](https://docs.pytest.org/) | Testing framework |
| [Uvicorn](https://www.uvicorn.org/) | ASGI server for running FastAPI |

