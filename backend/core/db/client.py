import os
import threading
from typing import Optional

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database


class MongoClientManager:
    """Thread-safe singleton manager for PyMongo client and database instances."""

    _lock = threading.Lock()
    _client: Optional[MongoClient] = None
    _db_name: Optional[str] = None

    @classmethod
    def get_client(cls) -> MongoClient:
        if cls._client is None:
            with cls._lock:
                if cls._client is None:
                    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
                    cls._client = MongoClient(
                        mongo_uri,
                        serverSelectionTimeoutMS=int(os.getenv("MONGO_TIMEOUT_MS", "5000")),
                        connectTimeoutMS=int(os.getenv("MONGO_CONNECT_TIMEOUT_MS", "5000")),
                        uuidRepresentation="standard",
                    )
        return cls._client

    @classmethod
    def get_database(cls) -> Database:
        db_name = cls._db_name or os.getenv("MONGO_DB_NAME", "ocfs_db")
        return cls.get_client()[db_name]

    @classmethod
    def set_client_override(cls, client: MongoClient, db_name: Optional[str] = None) -> None:
        """Override the underlying MongoClient (used in tests with mongomock)."""
        with cls._lock:
            cls._client = client
            if db_name:
                cls._db_name = db_name

    @classmethod
    def reset(cls) -> None:
        """Close and clear the cached MongoClient."""
        with cls._lock:
            if cls._client is not None:
                try:
                    cls._client.close()
                except Exception:
                    pass
            cls._client = None
            cls._db_name = None


def get_database() -> Database:
    return MongoClientManager.get_database()


def get_collection(name: str) -> Collection:
    return get_database()[name]
