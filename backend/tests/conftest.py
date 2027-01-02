import mongomock
import pytest

from core.db import MongoClientManager


@pytest.fixture(autouse=True)
def mock_mongodb():
    """Provide an isolated in-memory mongomock database for every test."""
    client = mongomock.MongoClient()
    MongoClientManager.set_client_override(client, db_name="ocfs_test_db")
    yield client["ocfs_test_db"]
    MongoClientManager.reset()
