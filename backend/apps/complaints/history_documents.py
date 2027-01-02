from typing import Optional

from pydantic import Field

from core.db.base_document import BaseDocument, PyObjectId


class ComplaintMessageDocument(BaseDocument):
    """Conversation message or private internal administrative note on a complaint."""

    complaint_id: PyObjectId
    sender_id: PyObjectId
    sender_role: str
    message: str = Field(min_length=1, max_length=5000)
    is_internal: bool = False
    attachment_ids: list[PyObjectId] = Field(default_factory=list)


class ComplaintStatusHistoryDocument(BaseDocument):
    """Immutable audit record of complaint status transitions."""

    complaint_id: PyObjectId
    from_status: Optional[str] = None
    to_status: str
    changed_by: PyObjectId
    reason: str = Field(default="", max_length=1000)


class ComplaintAssignmentDocument(BaseDocument):
    """Staff assignment history record for a complaint."""

    complaint_id: PyObjectId
    assigned_to: PyObjectId
    assigned_by: PyObjectId
    department_id: Optional[PyObjectId] = None
    notes: str = Field(default="", max_length=1000)


class ComplaintAttachmentDocument(BaseDocument):
    """Metadata for uploaded complaint evidence files."""

    complaint_id: Optional[PyObjectId] = None
    uploaded_by: PyObjectId
    original_filename: str = Field(min_length=1, max_length=255)
    stored_filename: str = Field(min_length=1, max_length=255)
    content_type: str = Field(min_length=3, max_length=100)
    size_bytes: int = Field(ge=1)
    sha256: str = Field(min_length=64, max_length=64)


class FeedbackRatingDocument(BaseDocument):
    """Student satisfaction rating and feedback after complaint resolution."""

    complaint_id: PyObjectId
    student_id: PyObjectId
    rating: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=2000)
