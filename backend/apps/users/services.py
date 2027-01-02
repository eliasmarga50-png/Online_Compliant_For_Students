from django.contrib.auth.hashers import make_password

from apps.audit.documents import AuditLogDocument
from apps.audit.repositories import AuditLogRepository
from apps.users.documents import UserDocument, UserRole
from apps.users.repositories import UserRepository
from apps.users.schemas import StudentRegisterRequest
from core.exceptions import ConflictError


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
            password_hash=make_password(payload.password),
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
