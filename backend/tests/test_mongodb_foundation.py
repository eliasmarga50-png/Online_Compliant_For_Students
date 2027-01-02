from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from bson import ObjectId
from django.test import Client
from pymongo.errors import ServerSelectionTimeoutError

from apps.audit.documents import AuditLogDocument, TokenBlacklistDocument
from apps.audit.repositories import SystemSettingRepository, TokenBlacklistRepository
from apps.complaints.documents import ComplaintDocument, ComplaintPriority, ComplaintStatus
from apps.complaints.history_documents import (
    ComplaintAssignmentDocument,
    ComplaintAttachmentDocument,
    ComplaintMessageDocument,
    ComplaintStatusHistoryDocument,
    FeedbackRatingDocument,
)
from apps.complaints.repositories import ComplaintRepository
from apps.departments.documents import ComplaintCategoryDocument, DepartmentDocument
from apps.departments.repositories import CategoryRepository, DepartmentRepository
from apps.notifications.documents import NotificationDocument, NotificationType
from apps.notifications.repositories import NotificationRepository
from apps.users.documents import UserDocument, UserRole
from apps.users.repositories import UserRepository
from core.db import get_database
from core.db.indexes import INDEX_DEFINITIONS, ensure_all_indexes
from core.db.repository import sanitize_filter
from core.exceptions import NotFoundError, ValidationError, custom_exception_handler
from core.pagination import paginate_repository, parse_pagination_params
from core.validators import (
    validate_email_address,
    validate_object_id,
    validate_password_strength,
    validate_schema,
)


def test_repository_crud_and_pagination(mock_mongodb):
    repo = DepartmentRepository()
    dept = DepartmentDocument(name="Computer Science", code="CS", contact_email="cs@univ.edu")
    inserted = repo.insert_one(dept.to_mongo())
    assert inserted["_id"] is not None

    fetched = repo.find_by_id(inserted["_id"])
    assert fetched["name"] == "Computer Science"

    updated = repo.update_by_id(inserted["_id"], {"sla_hours": 24})
    assert updated["sla_hours"] == 24

    page = paginate_repository(repo, page=1, page_size=10)
    assert page["total"] == 1
    assert len(page["items"]) == 1

    assert repo.delete_by_id(inserted["_id"]) is True
    assert repo.find_by_id(inserted["_id"]) is None


def test_sanitize_filter_strips_dangerous_operators():
    raw = {"status": "SUBMITTED", "$where": "this.a == 1", "nested": {"$function": "bad", "x": 1}}
    cleaned = sanitize_filter(raw)
    assert "$where" not in cleaned
    assert "$function" not in cleaned["nested"]
    assert cleaned["status"] == "SUBMITTED"
    assert cleaned["nested"]["x"] == 1


def test_validators_and_pagination_params():
    oid = validate_object_id(str(ObjectId()))
    assert isinstance(oid, ObjectId)

    with pytest.raises(ValidationError):
        validate_object_id("not-an-object-id")

    assert validate_email_address("  Student@Univ.EDU ") == "student@univ.edu"
    with pytest.raises(ValidationError):
        validate_email_address("invalid-email")

    assert validate_password_strength("SecurePass1") == "SecurePass1"
    with pytest.raises(ValidationError):
        validate_password_strength("weak")

    params = parse_pagination_params({"page": "0", "page_size": "500"})
    assert params.page == 1
    assert params.page_size == 100


def test_all_document_models_and_repositories():
    user_repo = UserRepository()
    user_doc = UserDocument(
        username="jdoe",
        email="jdoe@univ.edu",
        password_hash="hashed",
        role=UserRole.STUDENT,
        student_id="STU-001",
    )
    user = user_repo.insert_one(user_doc.to_mongo())
    user_id = str(user["_id"])
    assert "password_hash" not in user_doc.to_public_dict()

    cat_repo = CategoryRepository()
    cat = cat_repo.insert_one(
        ComplaintCategoryDocument(name="Academic", slug="academic").to_mongo()
    )

    comp_repo = ComplaintRepository()
    comp = comp_repo.insert_one(
        ComplaintDocument(
            tracking_number="OCFS-2027-000001",
            student_id=user_id,
            category_id=str(cat["_id"]),
            title="Grade discrepancy in CS101",
            description="My final exam score was not recorded properly.",
            status=ComplaintStatus.SUBMITTED,
            priority=ComplaintPriority.HIGH,
        ).to_mongo()
    )
    comp_id = str(comp["_id"])
    assert comp_repo.find_by_tracking_number("ocfs-2027-000001") is not None
    assert comp_repo.count_by_status() == {"SUBMITTED": 1}

    # History, message, assignment, attachment, rating
    msg = ComplaintMessageDocument(
        complaint_id=comp_id, sender_id=user_id, sender_role="STUDENT", message="Please review."
    )
    hist = ComplaintStatusHistoryDocument(
        complaint_id=comp_id, from_status=None, to_status="SUBMITTED", changed_by=user_id
    )
    assign = ComplaintAssignmentDocument(
        complaint_id=comp_id, assigned_to=user_id, assigned_by=user_id
    )
    attach = ComplaintAttachmentDocument(
        complaint_id=comp_id,
        uploaded_by=user_id,
        original_filename="evidence.pdf",
        stored_filename="uuid.pdf",
        content_type="application/pdf",
        size_bytes=1024,
        sha256="a" * 64,
    )
    rating = FeedbackRatingDocument(complaint_id=comp_id, student_id=user_id, rating=5)
    assert all(m.complaint_id == comp_id for m in (msg, hist, assign, attach, rating))

    # Notifications, Audit, Settings, Blacklist
    notif_repo = NotificationRepository()
    notif_repo.insert_one(
        NotificationDocument(
            user_id=user_id,
            title="Submitted",
            message="Complaint received",
            notification_type=NotificationType.COMPLAINT_SUBMITTED,
            complaint_id=comp_id,
        ).to_mongo()
    )
    assert notif_repo.count_unread(user_id) == 1
    assert notif_repo.mark_all_read(user_id) == 1
    assert notif_repo.count_unread(user_id) == 0

    audit_doc = AuditLogDocument(
        actor_id=user_id, actor_role="STUDENT", action="CREATE_COMPLAINT", resource_type="complaint"
    )
    assert audit_doc.action == "CREATE_COMPLAINT"

    settings_repo = SystemSettingRepository()
    settings_repo.set_value("default_sla_hours", 48, "Default SLA")
    assert settings_repo.get_by_key("default_sla_hours")["value"] == 48

    bl_repo = TokenBlacklistRepository()
    bl_doc = TokenBlacklistDocument(
        jti="jti-12345678",
        user_id=user_id,
        expires_at=datetime.now(UTC) + timedelta(days=1),
    )
    bl_repo.insert_one(bl_doc.to_mongo())
    assert bl_repo.is_revoked("jti-12345678") is True


def test_ensure_all_indexes():
    db = get_database()
    created = ensure_all_indexes(db)
    assert set(created.keys()) == set(INDEX_DEFINITIONS.keys())
    assert "uniq_users_email" in created["users"]
    assert "uniq_complaints_tracking_number" in created["complaints"]
    assert "ttl_token_blacklist_expires_at" in created["token_blacklist"]


def test_db_health_endpoint_ok_and_unavailable():
    client = Client()
    ok_resp = client.get("/api/v1/health/db/")
    assert ok_resp.status_code == 200
    body = ok_resp.json()
    assert body["success"] is True
    assert body["data"]["status"] == "ok"
    assert body["data"]["database"] == "ocfs_test_db"

    with patch("ocfs_project.views.get_database") as mock_get_db:
        mock_get_db.return_value.command.side_effect = ServerSelectionTimeoutError("timeout")
        err_resp = client.get("/api/v1/health/db/")
        assert err_resp.status_code == 503
        err_body = err_resp.json()
        assert err_body["success"] is False
        assert err_body["error"]["code"] == "database_unavailable"


def test_centralized_exception_handler_formats_app_errors():
    resp = custom_exception_handler(NotFoundError("Complaint not found."), {})
    assert resp.status_code == 404
    assert resp.data["success"] is False
    assert resp.data["error"]["code"] == "not_found"

    with pytest.raises(ValidationError):
        validate_schema(DepartmentDocument, {"name": "X", "code": "Y"})
