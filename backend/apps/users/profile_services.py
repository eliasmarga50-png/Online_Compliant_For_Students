from apps.users.documents import UserDocument
from apps.users.repositories import UserRepository
from apps.users.schemas import StudentProfileUpdateRequest
from core.exceptions import NotFoundError


class ProfileService:
    """Profile retrieval and update logic for authenticated users."""

    def __init__(self) -> None:
        self.user_repo = UserRepository()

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

    def update_student_profile(self, user_id: str, payload: StudentProfileUpdateRequest) -> dict:
        user_raw = self.user_repo.find_by_id(user_id)
        if not user_raw:
            raise NotFoundError("User profile not found.")

        updates: dict = {}
        for field in ("full_name", "department_id", "department_name", "year", "phone"):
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
