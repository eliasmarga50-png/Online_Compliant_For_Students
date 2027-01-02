from datetime import UTC, datetime

from apps.audit.documents import AuditLogDocument
from apps.audit.repositories import AuditLogRepository
from apps.users.documents import UserDocument
from apps.users.repositories import UserRepository
from core.exceptions import ConflictError, NotFoundError


class UserAdminService:
    """Administrative user lifecycle operations (suspension, activation, provisioning)."""

    def __init__(self) -> None:
        self.user_repo = UserRepository()
        self.audit_repo = AuditLogRepository()

    def suspend_user(
        self,
        target_user_id: str,
        reason: str,
        actor_id: str,
        actor_role: str,
    ) -> dict:
        if target_user_id == actor_id:
            raise ConflictError("Administrators cannot suspend their own account.")

        target_raw = self.user_repo.find_by_id(target_user_id)
        if not target_raw:
            raise NotFoundError("Target user not found.")

        updated_raw = self.user_repo.update_by_id(
            target_user_id,
            {
                "is_suspended": True,
                "suspension_reason": reason,
                "suspended_at": datetime.now(UTC),
                "suspended_by": actor_id,
            },
        )
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=actor_id,
                actor_role=actor_role,
                action="USER_SUSPENDED",
                resource_type="user",
                resource_id=target_user_id,
                details={"reason": reason},
            ).to_mongo()
        )
        return UserDocument.from_mongo(updated_raw).to_public_dict()

    def unsuspend_user(
        self,
        target_user_id: str,
        actor_id: str,
        actor_role: str,
    ) -> dict:
        target_raw = self.user_repo.find_by_id(target_user_id)
        if not target_raw:
            raise NotFoundError("Target user not found.")

        updated_raw = self.user_repo.update_by_id(
            target_user_id,
            {"is_suspended": False},
            unset_fields={"suspension_reason": "", "suspended_at": "", "suspended_by": ""},
        )
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=actor_id,
                actor_role=actor_role,
                action="USER_UNSUSPENDED",
                resource_type="user",
                resource_id=target_user_id,
            ).to_mongo()
        )
        return UserDocument.from_mongo(updated_raw).to_public_dict()
