from datetime import datetime, timezone
from typing import Any, Optional

from bson import ObjectId
from bson.errors import InvalidId
from pymongo.collection import Collection

from .client import get_collection

DISALLOWED_OPERATORS = {"$where", "$function", "$accumulator"}


def to_object_id(value: str | ObjectId) -> ObjectId:
    """Convert a string or ObjectId to bson.ObjectId, raising ValueError if invalid."""
    if isinstance(value, ObjectId):
        return value
    try:
        return ObjectId(str(value))
    except (InvalidId, TypeError) as exc:
        raise ValueError(f"Invalid ObjectId: {value}") from exc


def sanitize_filter(query: dict[str, Any]) -> dict[str, Any]:
    """Strip dangerous MongoDB evaluation operators from untrusted query filters."""
    cleaned: dict[str, Any] = {}
    for key, value in query.items():
        if key in DISALLOWED_OPERATORS:
            continue
        if isinstance(value, dict):
            cleaned[key] = sanitize_filter(value)
        elif isinstance(value, list):
            cleaned[key] = [
                sanitize_filter(item) if isinstance(item, dict) else item for item in value
            ]
        else:
            cleaned[key] = value
    return cleaned


class BaseRepository:
    """Base repository providing common PyMongo CRUD and aggregation operations."""

    collection_name: str = ""

    @property
    def collection(self) -> Collection:
        if not self.collection_name:
            raise ValueError("collection_name must be defined on repository subclass")
        return get_collection(self.collection_name)

    def find_by_id(self, doc_id: str | ObjectId, projection: Optional[dict] = None) -> Optional[dict]:
        try:
            oid = to_object_id(doc_id)
        except ValueError:
            return None
        return self.collection.find_one({"_id": oid}, projection)

    def find_one(
        self, filter_query: dict[str, Any], projection: Optional[dict] = None
    ) -> Optional[dict]:
        return self.collection.find_one(sanitize_filter(filter_query), projection)

    def find_many(
        self,
        filter_query: Optional[dict[str, Any]] = None,
        sort: Optional[list[tuple[str, int]]] = None,
        skip: int = 0,
        limit: int = 20,
        projection: Optional[dict] = None,
    ) -> list[dict]:
        query = sanitize_filter(filter_query or {})
        cursor = self.collection.find(query, projection)
        if sort:
            cursor = cursor.sort(sort)
        if skip > 0:
            cursor = cursor.skip(skip)
        if limit > 0:
            cursor = cursor.limit(limit)
        return list(cursor)

    def count(self, filter_query: Optional[dict[str, Any]] = None) -> int:
        query = sanitize_filter(filter_query or {})
        return self.collection.count_documents(query)

    def insert_one(self, document: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        doc = {**document}
        doc.setdefault("created_at", now)
        doc.setdefault("updated_at", now)
        result = self.collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    def update_by_id(
        self,
        doc_id: str | ObjectId,
        update_fields: dict[str, Any],
        unset_fields: Optional[dict[str, Any]] = None,
    ) -> Optional[dict]:
        oid = to_object_id(doc_id)
        payload: dict[str, Any] = {
            "$set": {**update_fields, "updated_at": datetime.now(timezone.utc)}
        }
        if unset_fields:
            payload["$unset"] = unset_fields
        return self.collection.find_one_and_update(
            {"_id": oid},
            payload,
            return_document=True,
        )

    def delete_by_id(self, doc_id: str | ObjectId) -> bool:
        try:
            oid = to_object_id(doc_id)
        except ValueError:
            return False
        result = self.collection.delete_one({"_id": oid})
        return result.deleted_count > 0

    def aggregate(self, pipeline: list[dict[str, Any]]) -> list[dict]:
        return list(self.collection.aggregate(pipeline))
