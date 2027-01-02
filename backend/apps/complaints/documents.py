from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import Field

from core.db.base_document import BaseDocument, PyObjectId


class ComplaintStatus(str, Enum):
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    AWAITING_STUDENT = "AWAITING_STUDENT"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"
    REJECTED = "REJECTED"
    ESCALATED = "ESCALATED"
    REOPENED = "REOPENED"


class ComplaintPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class AppealStatus(str, Enum):
    NONE = "NONE"
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


ALLOWED_STATUS_TRANSITIONS: dict[ComplaintStatus, set[ComplaintStatus]] = {
    ComplaintStatus.SUBMITTED: {
        ComplaintStatus.UNDER_REVIEW,
        ComplaintStatus.ASSIGNED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.UNDER_REVIEW: {
        ComplaintStatus.ASSIGNED,
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.AWAITING_STUDENT,
        ComplaintStatus.RESOLVED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.ASSIGNED: {
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.AWAITING_STUDENT,
        ComplaintStatus.RESOLVED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.IN_PROGRESS: {
        ComplaintStatus.AWAITING_STUDENT,
        ComplaintStatus.RESOLVED,
        ComplaintStatus.REJECTED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.AWAITING_STUDENT: {
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.RESOLVED,
        ComplaintStatus.CLOSED,
        ComplaintStatus.ESCALATED,
    },
    ComplaintStatus.RESOLVED: {
        ComplaintStatus.CLOSED,
        ComplaintStatus.REOPENED,
    },
    ComplaintStatus.CLOSED: {
        ComplaintStatus.REOPENED,
    },
    ComplaintStatus.REJECTED: {
        ComplaintStatus.REOPENED,
    },
    ComplaintStatus.ESCALATED: {
        ComplaintStatus.UNDER_REVIEW,
        ComplaintStatus.ASSIGNED,
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.RESOLVED,
        ComplaintStatus.REJECTED,
    },
    ComplaintStatus.REOPENED: {
        ComplaintStatus.UNDER_REVIEW,
        ComplaintStatus.ASSIGNED,
        ComplaintStatus.IN_PROGRESS,
        ComplaintStatus.ESCALATED,
    },
}


class ComplaintDocument(BaseDocument):
    """MongoDB document model for university student complaints."""

    tracking_number: str = Field(min_length=6, max_length=32)
    student_id: PyObjectId
    department_id: Optional[PyObjectId] = None
    category_id: Optional[PyObjectId] = None
    assigned_to: Optional[PyObjectId] = None

    title: str = Field(min_length=5, max_length=255)
    description: str = Field(min_length=10, max_length=5000)
    status: ComplaintStatus = ComplaintStatus.SUBMITTED
    priority: ComplaintPriority = ComplaintPriority.MEDIUM

    is_anonymous: bool = False
    is_confidential: bool = False
    attachment_ids: list[PyObjectId] = Field(default_factory=list)

    due_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    reopened_count: int = Field(default=0, ge=0)

    appeal_status: AppealStatus = AppealStatus.NONE
    appeal_reason: Optional[str] = Field(default=None, max_length=2000)
    rating_submitted: bool = False
