from typing import Any

from core.db.repository import BaseRepository


class AuditLogRepository(BaseRepository):
    collection_name = "audit_logs"


class SystemSettingRepository(BaseRepository):
    collection_name = "system_settings"

    def get_by_key(self, key: str) -> dict | None:
        return self.find_one({"key": key.strip()})

    def set_value(
        self, key: str, value: Any, description: str = "", updated_by: str | None = None
    ) -> dict:
        existing = self.get_by_key(key)
        if existing:
            return self.update_by_id(
                existing["_id"],
                {
                    "value": value,
                    "description": description or existing.get("description", ""),
                    "updated_by": updated_by,
                },
            )
        return self.insert_one(
            {
                "key": key.strip(),
                "value": value,
                "description": description,
                "updated_by": updated_by,
            }
        )


class TokenBlacklistRepository(BaseRepository):
    collection_name = "token_blacklist"

    def is_revoked(self, jti: str) -> bool:
        return self.find_one({"jti": jti}) is not None
