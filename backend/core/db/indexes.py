from pymongo import ASCENDING, DESCENDING, IndexModel
from pymongo.database import Database

INDEX_DEFINITIONS: dict[str, list[IndexModel]] = {
    "users": [
        IndexModel([("email", ASCENDING)], unique=True, name="uniq_users_email"),
        IndexModel([("username", ASCENDING)], unique=True, name="uniq_users_username"),
        IndexModel(
            [("student_id", ASCENDING)],
            unique=True,
            sparse=True,
            name="uniq_users_student_id_sparse",
        ),
        IndexModel([("role", ASCENDING), ("department_id", ASCENDING)], name="idx_users_role_dept"),
    ],
    "departments": [
        IndexModel([("code", ASCENDING)], unique=True, name="uniq_departments_code"),
        IndexModel([("name", ASCENDING)], unique=True, name="uniq_departments_name"),
    ],
    "complaint_categories": [
        IndexModel([("slug", ASCENDING)], unique=True, name="uniq_categories_slug"),
        IndexModel([("is_active", ASCENDING)], name="idx_categories_active"),
    ],
    "complaints": [
        IndexModel(
            [("tracking_number", ASCENDING)],
            unique=True,
            name="uniq_complaints_tracking_number",
        ),
        IndexModel(
            [("student_id", ASCENDING), ("created_at", DESCENDING)],
            name="idx_complaints_student_created",
        ),
        IndexModel(
            [("department_id", ASCENDING), ("status", ASCENDING), ("created_at", DESCENDING)],
            name="idx_complaints_dept_status_created",
        ),
        IndexModel(
            [("assigned_to", ASCENDING), ("status", ASCENDING)],
            name="idx_complaints_assigned_status",
        ),
        IndexModel(
            [("status", ASCENDING), ("priority", ASCENDING), ("created_at", DESCENDING)],
            name="idx_complaints_status_priority_created",
        ),
    ],
    "complaint_messages": [
        IndexModel(
            [("complaint_id", ASCENDING), ("created_at", ASCENDING)],
            name="idx_messages_complaint_created",
        ),
    ],
    "complaint_status_history": [
        IndexModel(
            [("complaint_id", ASCENDING), ("created_at", ASCENDING)],
            name="idx_status_history_complaint_created",
        ),
    ],
    "complaint_assignments": [
        IndexModel(
            [("complaint_id", ASCENDING), ("created_at", DESCENDING)],
            name="idx_assignments_complaint_created",
        ),
    ],
    "complaint_attachments": [
        IndexModel([("complaint_id", ASCENDING)], name="idx_attachments_complaint"),
    ],
    "feedback_ratings": [
        IndexModel([("complaint_id", ASCENDING)], unique=True, name="uniq_ratings_complaint"),
    ],
    "notifications": [
        IndexModel(
            [("user_id", ASCENDING), ("is_read", ASCENDING), ("created_at", DESCENDING)],
            name="idx_notifications_user_read_created",
        ),
    ],
    "audit_logs": [
        IndexModel(
            [("actor_id", ASCENDING), ("created_at", DESCENDING)],
            name="idx_audit_actor_created",
        ),
        IndexModel(
            [("resource_type", ASCENDING), ("resource_id", ASCENDING), ("created_at", DESCENDING)],
            name="idx_audit_resource_created",
        ),
    ],
    "system_settings": [
        IndexModel([("key", ASCENDING)], unique=True, name="uniq_system_settings_key"),
    ],
    "token_blacklist": [
        IndexModel([("jti", ASCENDING)], unique=True, name="uniq_token_blacklist_jti"),
        IndexModel(
            [("expires_at", ASCENDING)],
            expireAfterSeconds=0,
            name="ttl_token_blacklist_expires_at",
        ),
    ],
}


def ensure_all_indexes(db: Database) -> dict[str, list[str]]:
    """Create all declared MongoDB indexes idempotently and return created index names."""
    created: dict[str, list[str]] = {}
    for collection_name, indexes in INDEX_DEFINITIONS.items():
        if indexes:
            names = db[collection_name].create_indexes(indexes)
            created[collection_name] = names
    return created
