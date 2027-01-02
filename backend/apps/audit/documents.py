from datetime import datetime
from typing import Any, Optional

from pydantic import Field

from core.db.base_document import BaseDocument, PyObjectId


class AuditLogDocument(BaseDocument):
    """Immutable audit log entry for security and administrative actions."""

    actor_id: Optional[PyObjectId] = None
    actor_role: str = Field(default="SYSTEM", max_length=30)
    action: str = Field(min_length=2, max_length=100)
    resource_type: str = Field(min_length=2, max_length=60)
    resource_id: Optional[str] = Field(default=None, max_length=64)
    details: dict[str, Any] = Field(default_factory=dict)
    ip_address: Optional[str] = Field(default=None, max_length=64)
    request_id: Optional[str] = Field(default=None, max_length=64)


class SystemSettingDocument(BaseDocument):
    """Key-value institutional configuration setting."""

    key: str = Field(min_length=2, max_length=100)
    value: Any
    description: str = Field(default="", max_length=300)
    updated_by: Optional[PyObjectId] = None


class TokenBlacklistDocument(BaseDocument):
    """Revoked JWT refresh token entry with TTL expiration."""

    jti: str = Field(min_length=8, max_length=128)
    user_id: PyObjectId
    expires_at: datetime
