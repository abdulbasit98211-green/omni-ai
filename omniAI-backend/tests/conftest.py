import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

# Mock the database before importing main or any routers
# This prevents ConnectionPool from running during tests.
db_mock_conn = MagicMock()
db_mock_cursor = MagicMock()
db_mock_conn.cursor.return_value.__enter__.return_value = db_mock_cursor

# Mock core.database.pool globally to intercept all database connections
@pytest.fixture(autouse=True)
def mock_db():
    with patch("core.database.pool") as mock_pool:
        # pool.connection() context manager yields mock_conn
        mock_pool.connection.return_value.__enter__.return_value = db_mock_conn
        yield mock_pool

# Mock require_user using dependency overrides so we don't need token headers
@pytest.fixture(autouse=True)
def mock_auth():
    from main import app
    from core.auth import require_user
    app.dependency_overrides[require_user] = lambda: "test-user-123"
    yield
    app.dependency_overrides.clear()

@pytest.fixture
def client(mock_db, mock_auth):
    # Import inside the fixture to ensure mocks are applied first
    from main import app
    with TestClient(app) as c:
        yield c

@pytest.fixture
def mock_conn():
    return db_mock_conn

@pytest.fixture
def mock_cursor():
    return db_mock_cursor
