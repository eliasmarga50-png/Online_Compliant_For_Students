from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import Field

from core.db.base_document import BaseDocument, PyObjectId


class NotificationType(str, Enum):
    COMPLAINT_SUBMITTED = "COMPLAINT_SUBMITTED"
    STATUS_CHANGED = "STATUS_CHANGED"
    NEW_MESSAGE = "NEW_MESSAGE"
    ASSIGNED = "ASSIGNED"
    ESCALATED = "ESCALATED"
    APPEAL_DECISION = "APPEAL_DECISION"
    SYSTEM = "SYSTEM"


class NotificationDocument(BaseDocument):
    """MongoDB document model for in-app user notifications."""

    user_id: PyObjectId
    title: str = Field(min_length=2, max_length=200)
    message: str = Field(min_length=2, max_length=1000)
    notification_type: NotificationType = NotificationType.SYSTEM
    complaint_id: Optional[PyObjectId] = None
    is_read: bool = False
    read_at: Optional[datetime] = None
