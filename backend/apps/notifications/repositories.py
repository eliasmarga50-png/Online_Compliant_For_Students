from datetime import datetime, timezone

from core.db.repository import BaseRepository


class NotificationRepository(BaseRepository):
    collection_name = "notifications"

    def count_unread(self, user_id: str) -> int:
        return self.count({"user_id": user_id, "is_read": False})

    def mark_all_read(self, user_id: str) -> int:
        result = self.collection.update_many(
            {"user_id": user_id, "is_read": False},
            {"$set": {"is_read": True, "read_at": datetime.now(timezone.utc)}},
        )
        return result.modified_count
