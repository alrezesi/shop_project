import os
import pytest
import uuid
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# ============================================================
# STEP 1: Set DATABASE_URL to a temporary file BEFORE importing app
# ============================================================
# Generate a unique file name for the test database
TEST_DB_FILE = f"./test_{uuid.uuid4().hex[:8]}.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_FILE}"

# ============================================================
# STEP 2: Import app modules (they will use the test DB)
# ============================================================
from app.main import app
from app.database.base import Base
from app.database.session import engine, SessionLocal, get_db


@pytest.fixture(scope="function")
def db_session():
    """
    Create a fresh database session using the test database file.
    Enable foreign key constraints.
    """
    # Enable foreign keys on the connection
    with engine.connect() as conn:
        conn.execute(text("PRAGMA foreign_keys=ON"))

    # Create all tables
    Base.metadata.create_all(bind=engine)

    # Create a session
    session = SessionLocal()

    yield session

    # Clean up after test
    session.rollback()
    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

    # Delete the test database file
    if os.path.exists(TEST_DB_FILE):
        os.remove(TEST_DB_FILE)


@pytest.fixture(scope="function")
def client(db_session):
    """
    Override get_db dependency to use the test session.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    # Clear overrides after test
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def sample_product_data():
    return {"name": "Test Laptop", "price": 1200.50, "stock": 10}


@pytest.fixture(scope="function")
def sample_customer_data():
    return {"full_name": "John Doe", "email": "john@test.com", "phone": "123456789"}


@pytest.fixture(scope="function")
def sample_order_data():
    return {"customer_id": 1, "product_id": 1, "quantity": 3, "order_date": "2026-07-12"}