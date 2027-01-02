from typing import Optional

from core.db.repository import BaseRepository


class DepartmentRepository(BaseRepository):
    """Repository for the `departments` MongoDB collection."""

    collection_name = "departments"

    def find_by_code(self, code: str) -> Optional[dict]:
        return self.find_one({"code": code.strip().upper()})

    def list_active(self) -> list[dict]:
        return self.find_many({"is_active": True}, sort=[("name", 1)], limit=200)


class CategoryRepository(BaseRepository):
    """Repository for the `complaint_categories` MongoDB collection."""

    collection_name = "complaint_categories"

    def find_by_slug(self, slug: str) -> Optional[dict]:
        return self.find_one({"slug": slug.strip().lower()})

    def list_active(self) -> list[dict]:
        return self.find_many({"is_active": True}, sort=[("name", 1)], limit=200)
