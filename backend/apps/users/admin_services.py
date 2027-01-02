from datetime import UTC, datetime

from apps.audit.documents import AuditLogDocument
from apps.audit.repositories import AuditLogRepository
from apps.users.documents import UserDocument, UserRole
from apps.users.repositories import UserRepository
from apps.users.schemas import AdminCreateUserRequest, AdminUpdateUserRequest
from core.exceptions import ConflictError, NotFoundError
from core.pagination import paginate_repository
from core.security import hash_password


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

    def list_users(
        self,
        page: int = 1,
        page_size: int = 20,
        role: str | None = None,
        department_id: str | None = None,
        is_suspended: str | None = None,
        search: str | None = None,
    ) -> dict:
        query: dict = {}
        if role:
            query["role"] = role.upper()
        if department_id:
            query["department_id"] = department_id
        if is_suspended in {"true", "false"}:
            query["is_suspended"] = is_suspended == "true"
        if search:
            query["$or"] = [
                {"username": {"$regex": search, "$options": "i"}},
                {"email": {"$regex": search, "$options": "i"}},
                {"full_name": {"$regex": search, "$options": "i"}},
                {"student_id": {"$regex": search, "$options": "i"}},
            ]
        return paginate_repository(
            self.user_repo,
            filter_query=query,
            sort=[("created_at", -1)],
            page=page,
            page_size=page_size,
            serializer_fn=lambda doc: UserDocument.from_mongo(doc).to_public_dict(),
        )

    def get_user(self, user_id: str) -> dict:
        user_raw = self.user_repo.find_by_id(user_id)
        if not user_raw:
            raise NotFoundError("User not found.")
        return UserDocument.from_mongo(user_raw).to_public_dict()

    def create_user(
        self, payload: AdminCreateUserRequest, actor_id: str, actor_role: str
    ) -> dict:
        if self.user_repo.find_by_email(payload.email):
            raise ConflictError("An account with this email already exists.")
        if self.user_repo.find_by_username(payload.username):
            raise ConflictError("This username is already taken.")
        if payload.student_id and self.user_repo.find_by_student_id(payload.student_id):
            raise ConflictError("This student ID is already registered.")

        doc = UserDocument(
            username=payload.username,
            email=payload.email,
            password_hash=hash_password(payload.password),
            full_name=payload.full_name,
            role=UserRole(payload.role),
            department_id=payload.department_id,
            department_name=payload.department_name,
            student_id=payload.student_id,
            is_active=True,
            is_verified=True,
        )
        inserted = self.user_repo.insert_one(doc.to_mongo())
        hydrated = UserDocument.from_mongo(inserted)
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=actor_id,
                actor_role=actor_role,
                action="ADMIN_CREATED_USER",
                resource_type="user",
                resource_id=hydrated.id,
                details={"role": payload.role, "email": payload.email},
            ).to_mongo()
        )
        return hydrated.to_public_dict()

    def update_user(
        self, target_user_id: str, payload: AdminUpdateUserRequest, actor_id: str, actor_role: str
    ) -> dict:
        if not self.user_repo.find_by_id(target_user_id):
            raise NotFoundError("User not found.")
        updates = {k: v for k, v in payload.model_dump().items() if v is not None}
        if not updates:
            return self.get_user(target_user_id)
        updated_raw = self.user_repo.update_by_id(target_user_id, updates)
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=actor_id,
                actor_role=actor_role,
                action="ADMIN_UPDATED_USER",
                resource_type="user",
                resource_id=target_user_id,
                details=updates,
            ).to_mongo()
        )
        return UserDocument.from_mongo(updated_raw).to_public_dict()

    def activate_user(self, target_user_id: str, actor_id: str, actor_role: str) -> dict:
        if not self.user_repo.find_by_id(target_user_id):
            raise NotFoundError("User not found.")
        updated_raw = self.user_repo.update_by_id(
            target_user_id, {"is_active": True, "is_verified": True}
        )
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=actor_id,
                actor_role=actor_role,
                action="ADMIN_ACTIVATED_USER",
                resource_type="user",
                resource_id=target_user_id,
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

    def list_users(
        self,
        page: int = 1,
        page_size: int = 20,
        role: str | None = None,
        department_id: str | None = None,
        is_suspended: str | None = None,
        search: str | None = None,
    ) -> dict:
        query: dict = {}
        if role:
            query["role"] = role.upper()
        if department_id:
            query["department_id"] = department_id
        if is_suspended in {"true", "false"}:
            query["is_suspended"] = is_suspended == "true"
        if search:
            query["$or"] = [
                {"username": {"$regex": search, "$options": "i"}},
                {"email": {"$regex": search, "$options": "i"}},
                {"full_name": {"$regex": search, "$options": "i"}},
                {"student_id": {"$regex": search, "$options": "i"}},
            ]
        return paginate_repository(
            self.user_repo,
            filter_query=query,
            sort=[("created_at", -1)],
            page=page,
            page_size=page_size,
            serializer_fn=lambda doc: UserDocument.from_mongo(doc).to_public_dict(),
        )

    def get_user(self, user_id: str) -> dict:
        user_raw = self.user_repo.find_by_id(user_id)
        if not user_raw:
            raise NotFoundError("User not found.")
        return UserDocument.from_mongo(user_raw).to_public_dict()

    def create_user(
        self, payload: AdminCreateUserRequest, actor_id: str, actor_role: str
    ) -> dict:
        if self.user_repo.find_by_email(payload.email):
            raise ConflictError("An account with this email already exists.")
        if self.user_repo.find_by_username(payload.username):
            raise ConflictError("This username is already taken.")
        if payload.student_id and self.user_repo.find_by_student_id(payload.student_id):
            raise ConflictError("This student ID is already registered.")

        doc = UserDocument(
            username=payload.username,
            email=payload.email,
            password_hash=hash_password(payload.password),
            full_name=payload.full_name,
            role=UserRole(payload.role),
            department_id=payload.department_id,
            department_name=payload.department_name,
            student_id=payload.student_id,
            is_active=True,
            is_verified=True,
        )
        inserted = self.user_repo.insert_one(doc.to_mongo())
        hydrated = UserDocument.from_mongo(inserted)
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=actor_id,
                actor_role=actor_role,
                action="ADMIN_CREATED_USER",
                resource_type="user",
                resource_id=hydrated.id,
                details={"role": payload.role, "email": payload.email},
            ).to_mongo()
        )
        return hydrated.to_public_dict()

    def update_user(
        self, target_user_id: str, payload: AdminUpdateUserRequest, actor_id: str, actor_role: str
    ) -> dict:
        if not self.user_repo.find_by_id(target_user_id):
            raise NotFoundError("User not found.")
        updates = {k: v for k, v in payload.model_dump().items() if v is not None}
        if not updates:
            return self.get_user(target_user_id)
        updated_raw = self.user_repo.update_by_id(target_user_id, updates)
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=actor_id,
                actor_role=actor_role,
                action="ADMIN_UPDATED_USER",
                resource_type="user",
                resource_id=target_user_id,
                details=updates,
            ).to_mongo()
        )
        return UserDocument.from_mongo(updated_raw).to_public_dict()

    def activate_user(self, target_user_id: str, actor_id: str, actor_role: str) -> dict:
        if not self.user_repo.find_by_id(target_user_id):
            raise NotFoundError("User not found.")
        updated_raw = self.user_repo.update_by_id(
            target_user_id, {"is_active": True, "is_verified": True}
        )
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=actor_id,
                actor_role=actor_role,
                action="ADMIN_ACTIVATED_USER",
                resource_type="user",
                resource_id=target_user_id,
            ).to_mongo()
        )
        return UserDocument.from_mongo(updated_raw).to_public_dict()
