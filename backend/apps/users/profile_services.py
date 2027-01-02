from apps.audit.documents import AuditLogDocument
from apps.audit.repositories import AuditLogRepository
from apps.users.documents import UserDocument
from apps.users.repositories import UserRepository
from apps.users.schemas import (
    AdminProfileUpdateRequest,
    ChangePasswordRequest,
    StudentProfileUpdateRequest,
)
from core.exceptions import AuthenticationError, NotFoundError
from core.security import hash_password, verify_password


class ProfileService:
    """Profile retrieval, update, and password-change logic for all roles."""

    def __init__(self) -> None:
        self.user_repo = UserRepository()
        self.audit_repo = AuditLogRepository()

    def get_profile(self, user_id: str) -> dict:
        user_raw = self.user_repo.find_by_id(user_id)
        if not user_raw:
            raise NotFoundError("User profile not found.")
        return UserDocument.from_mongo(user_raw).to_public_dict()

    def _merge_preferences(self, current_prefs: dict, updates: dict) -> dict:
        merged = {**current_prefs}
        for key, value in updates.items():
            if value is not None:
                merged[key] = value
        return merged

    def _apply_profile_updates(self, user_id: str, user_raw: dict, payload, fields: tuple[str, ...]) -> dict:
        updates: dict = {}
        for field in fields:
            val = getattr(payload, field)
            if val is not None:
                updates[field] = val

        if payload.notification_preferences is not None:
            current_prefs = user_raw.get("notification_preferences") or {}
            updates["notification_preferences"] = self._merge_preferences(
                current_prefs, payload.notification_preferences.model_dump()
            )

        if not updates:
            return UserDocument.from_mongo(user_raw).to_public_dict()

        updated_raw = self.user_repo.update_by_id(user_id, updates)
        return UserDocument.from_mongo(updated_raw).to_public_dict()

    def update_student_profile(self, user_id: str, payload: StudentProfileUpdateRequest) -> dict:
        user_raw = self.user_repo.find_by_id(user_id)
        if not user_raw:
            raise NotFoundError("User profile not found.")
        return self._apply_profile_updates(
            user_id, user_raw, payload, ("full_name", "department_id", "department_name", "year", "phone")
        )

    def update_admin_profile(self, user_id: str, payload: AdminProfileUpdateRequest) -> dict:
        user_raw = self.user_repo.find_by_id(user_id)
        if not user_raw:
            raise NotFoundError("User profile not found.")
        return self._apply_profile_updates(user_id, user_raw, payload, ("full_name", "phone"))

    def change_password(self, user_id: str, role: str, payload: ChangePasswordRequest) -> None:
        user_raw = self.user_repo.find_by_id(user_id)
        if not user_raw:
            raise NotFoundError("User account not found.")
        if not verify_password(payload.current_password, user_raw.get("password_hash", "")):
            raise AuthenticationError("Current password is incorrect.")

        self.user_repo.update_by_id(user_id, {"password_hash": hash_password(payload.new_password)})
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=user_id,
                actor_role=role,
                action="PASSWORD_CHANGED",
                resource_type="user",
                resource_id=user_id,
            ).to_mongo()
        )
