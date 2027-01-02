from datetime import UTC, datetime, timedelta

from core.db.repository import BaseRepository
from core.security import generate_secure_token, hash_token


class UserTokenRepository(BaseRepository):
    """Stores hashed one-time tokens for password reset and account activation."""

    collection_name = "user_tokens"

    def create_token(self, user_id: str, purpose: str, ttl_minutes: int = 30) -> str:
        raw_token = generate_secure_token(32)
        self.insert_one(
            {
                "user_id": user_id,
                "purpose": purpose,
                "token_hash": hash_token(raw_token),
                "used": False,
                "expires_at": datetime.now(UTC) + timedelta(minutes=ttl_minutes),
            }
        )
        return raw_token

    def consume_valid_token(self, raw_token: str, purpose: str) -> dict | None:
        token_hash = hash_token(raw_token)
        doc = self.find_one({"token_hash": token_hash, "purpose": purpose, "used": False})
        if not doc:
            return None
        expires_at = doc.get("expires_at")
        if expires_at is not None:
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=UTC)
            if expires_at < datetime.now(UTC):
                return None
        self.update_by_id(doc["_id"], {"used": True, "used_at": datetime.now(UTC)})
        return doc
