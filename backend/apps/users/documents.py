from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

from core.db.base_document import BaseDocument, PyObjectId


class UserRole(str, Enum):
    STUDENT = "STUDENT"
    ADMIN = "ADMIN"
    SUPERADMIN = "SUPERADMIN"


class NotificationPreferences(BaseModel):
    email_enabled: bool = True
    in_app_enabled: bool = True
    status_updates: bool = True
    new_messages: bool = True
    escalations: bool = True


class UserDocument(BaseDocument):
    """MongoDB document model for university users (students, admins, superadmins)."""

    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=255)
    password_hash: str
    full_name: str = Field(default="", max_length=150)
    role: UserRole = UserRole.STUDENT

    # Student & Departmental profile metadata
    student_id: Optional[str] = Field(default=None, max_length=50)
    department_id: Optional[PyObjectId] = None
    department_name: Optional[str] = Field(default=None, max_length=120)
    year: Optional[int] = Field(default=None, ge=1, le=8)
    phone: Optional[str] = Field(default=None, max_length=30)

    # Account lifecycle & security state
    is_active: bool = True
    is_suspended: bool = False
    is_verified: bool = False
    notification_preferences: NotificationPreferences = Field(
        default_factory=NotificationPreferences
    )
    last_login_at: Optional[datetime] = None

    def to_public_dict(self) -> dict:
        """Return safe user representation without password_hash."""
        data = self.model_dump(exclude={"password_hash"})
        return data
