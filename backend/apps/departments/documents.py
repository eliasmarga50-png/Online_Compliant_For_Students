from pydantic import Field

from core.db.base_document import BaseDocument, PyObjectId


class DepartmentDocument(BaseDocument):
    """MongoDB document model for university departments."""

    name: str = Field(min_length=2, max_length=120)
    code: str = Field(min_length=2, max_length=20)
    description: str = Field(default="", max_length=500)
    contact_email: str | None = Field(default=None, max_length=255)
    head_admin_id: PyObjectId | None = None
    sla_hours: int = Field(default=48, ge=1, le=720)
    is_active: bool = True


class ComplaintCategoryDocument(BaseDocument):
    """MongoDB document model for configurable complaint categories and routing."""

    name: str = Field(min_length=2, max_length=100)
    slug: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=500)
    default_department_id: PyObjectId | None = None
    default_priority: str = Field(default="MEDIUM")
    is_active: bool = True
