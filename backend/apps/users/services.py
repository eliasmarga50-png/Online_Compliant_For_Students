from datetime import UTC, datetime

from apps.audit.documents import AuditLogDocument
from apps.audit.repositories import AuditLogRepository
from apps.users.documents import UserDocument, UserRole
from apps.users.repositories import UserRepository
from apps.users.schemas import LoginRequest, StudentRegisterRequest
from core.exceptions import AuthenticationError, ConflictError, PermissionDeniedError
from core.jwt_service import create_token_pair
from core.security import hash_password, verify_password


class AuthService:
    """Authentication and registration business logic."""

    def __init__(self) -> None:
        self.user_repo = UserRepository()
        self.audit_repo = AuditLogRepository()

    def register_student(
        self, payload: StudentRegisterRequest, ip_address: str | None = None
    ) -> dict:
        if self.user_repo.find_by_email(payload.email):
            raise ConflictError("An account with this email already exists.")
        if self.user_repo.find_by_username(payload.username):
            raise ConflictError("This username is already taken.")
        if self.user_repo.find_by_student_id(payload.student_id):
            raise ConflictError("This student ID is already registered.")

        user_doc = UserDocument(
            username=payload.username,
            email=payload.email,
            password_hash=hash_password(payload.password),
            full_name=payload.full_name,
            role=UserRole.STUDENT,
            student_id=payload.student_id,
            department_id=payload.department_id,
            department_name=payload.department_name,
            year=payload.year,
            phone=payload.phone,
            is_active=True,
            is_suspended=False,
            is_verified=False,
        )
        inserted = self.user_repo.insert_one(user_doc.to_mongo())
        hydrated = UserDocument.from_mongo(inserted)

        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=hydrated.id,
                actor_role=UserRole.STUDENT.value,
                action="STUDENT_REGISTERED",
                resource_type="user",
                resource_id=hydrated.id,
                details={"email": hydrated.email, "student_id": hydrated.student_id},
                ip_address=ip_address,
            ).to_mongo()
        )
        return hydrated.to_public_dict()

    def login(self, payload: LoginRequest, ip_address: str | None = None) -> dict:
        identifier = payload.identifier
        user_raw = (
            self.user_repo.find_by_email(identifier)
            if "@" in identifier
            else self.user_repo.find_by_username(identifier)
        )
        if not user_raw or not verify_password(payload.password, user_raw.get("password_hash", "")):
            raise AuthenticationError("Invalid email/username or password.")

        user = UserDocument.from_mongo(user_raw)
        if user.is_suspended:
            raise PermissionDeniedError("Your account has been suspended. Contact an administrator.")
        if not user.is_active:
            raise PermissionDeniedError("Your account is inactive. Please activate it first.")

        now = datetime.now(UTC)
        self.user_repo.update_by_id(user.id, {"last_login_at": now})
        tokens = create_token_pair(
            user_id=user.id,
            role=user.role.value if hasattr(user.role, "value") else str(user.role),
            department_id=user.department_id,
        )

        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=user.id,
                actor_role=str(user.role),
                action="USER_LOGIN",
                resource_type="user",
                resource_id=user.id,
                ip_address=ip_address,
            ).to_mongo()
        )
        return {"user": user.to_public_dict(), "tokens": tokens}
