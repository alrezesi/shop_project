import pytest
from fastapi.testclient import TestClient


# Import the database module to override the path
import app.database as db_module
from app.main import app
from app.database import create_tables


@pytest.fixture
def test_db(tmp_path):
    """
    Create a temporary SQLite database file for testing.
    Overrides the global DATABASE_PATH in app.database to point to this temp file.
    """
    # Create a temporary file path (e.g., /tmp/pytest-xxx/test_store.db)
    temp_db_path = tmp_path / "test_store.db"
    # Override the global path used in app.database
    db_module.DATABASE_PATH = str(temp_db_path)

    # Create all tables in the new temporary database
    create_tables()

    # Return the path (optional, used for debugging)
    return temp_db_path


@pytest.fixture
def client(test_db):
    """
    Create a TestClient for the FastAPI application.
    Uses the temporary database defined in the 'test_db' fixture.
    """
    return TestClient(app)