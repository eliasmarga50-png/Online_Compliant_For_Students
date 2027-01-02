from typing import Optional

from core.db.repository import BaseRepository, to_object_id


class UserRepository(BaseRepository):
    """Repository for the `users` MongoDB collection."""

    collection_name = "users"

    def find_by_email(self, email: str) -> Optional[dict]:
        return self.find_one({"email": email.strip().lower()})

    def find_by_username(self, username: str) -> Optional[dict]:
        return self.find_one({"username": username.strip()})

    def find_by_student_id(self, student_id: str) -> Optional[dict]:
        return self.find_one({"student_id": student_id.strip()})

    def find_department_admins(self, department_id: str) -> list[dict]:
        return self.find_many(
            {
                "role": "ADMIN",
                "department_id": str(to_object_id(department_id)),
                "is_active": True,
                "is_suspended": False,
            },
            limit=100,
        )
