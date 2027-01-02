from datetime import UTC, datetime

from django.conf import settings
from django.core.mail import send_mail

from apps.audit.documents import AuditLogDocument, TokenBlacklistDocument
from apps.audit.repositories import AuditLogRepository, TokenBlacklistRepository
from apps.users.documents import UserDocument, UserRole
from apps.users.repositories import UserRepository
from apps.users.schemas import (
    AccountActivationRequest,
    LoginRequest,
    PasswordResetConfirmRequest,
    PasswordResetRequest,
    RefreshTokenRequest,
    ResendActivationRequest,
    StudentRegisterRequest,
)
from apps.users.token_repository import UserTokenRepository
from core.exceptions import (
    AuthenticationError,
    ConflictError,
    PermissionDeniedError,
    ValidationError,
)
from core.jwt_service import create_token_pair, decode_token
from core.security import hash_password, verify_password


class AuthService:
    """Authentication and registration business logic."""

    def __init__(self) -> None:
        self.user_repo = UserRepository()
        self.audit_repo = AuditLogRepository()
        self.blacklist_repo = TokenBlacklistRepository()
        self.token_repo = UserTokenRepository()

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

    def _revoke_refresh_token(self, payload: dict) -> None:
        jti = payload.get("jti")
        user_id = payload.get("sub")
        exp = payload.get("exp")
        expires_at = (
            datetime.fromtimestamp(exp, tz=UTC)
            if isinstance(exp, (int, float))
            else datetime.now(UTC)
        )
        if jti and user_id and not self.blacklist_repo.is_revoked(jti):
            self.blacklist_repo.insert_one(
                TokenBlacklistDocument(
                    jti=jti,
                    user_id=str(user_id),
                    expires_at=expires_at,
                ).to_mongo()
            )

    def refresh_tokens(self, payload: RefreshTokenRequest) -> dict:
        token_data = decode_token(payload.refresh, expected_type="refresh")
        jti = token_data.get("jti")
        if not jti or self.blacklist_repo.is_revoked(jti):
            raise AuthenticationError("Refresh token has been revoked or already used.")

        user_raw = self.user_repo.find_by_id(token_data["sub"])
        if not user_raw:
            raise AuthenticationError("User account no longer exists.")

        user = UserDocument.from_mongo(user_raw)
        if user.is_suspended:
            raise PermissionDeniedError("Your account has been suspended.")
        if not user.is_active:
            raise PermissionDeniedError("Your account is inactive.")

        # Rotate refresh token: revoke old JTI and issue a fresh pair
        self._revoke_refresh_token(token_data)
        tokens = create_token_pair(
            user_id=user.id,
            role=user.role.value if hasattr(user.role, "value") else str(user.role),
            department_id=user.department_id,
        )
        return {"tokens": tokens}

    def logout(self, payload: RefreshTokenRequest, actor_id: str, actor_role: str) -> None:
        token_data = decode_token(payload.refresh, expected_type="refresh")
        self._revoke_refresh_token(token_data)
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=actor_id,
                actor_role=actor_role,
                action="USER_LOGOUT",
                resource_type="user",
                resource_id=actor_id,
            ).to_mongo()
        )

    def request_password_reset(self, payload: PasswordResetRequest) -> None:
        user_raw = self.user_repo.find_by_email(payload.email)
        if not user_raw:
            return
        user_id = str(user_raw["_id"])
        raw_token = self.token_repo.create_token(user_id, purpose="password_reset", ttl_minutes=30)
        send_mail(
            subject="OCFS Password Reset Request",
            message=f"Use the following token to reset your password: {raw_token}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_raw["email"]],
            fail_silently=True,
        )

    def confirm_password_reset(self, payload: PasswordResetConfirmRequest) -> None:
        token_doc = self.token_repo.consume_valid_token(payload.token, purpose="password_reset")
        if not token_doc:
            raise ValidationError("Password reset token is invalid or has expired.")
        user_id = str(token_doc["user_id"])
        self.user_repo.update_by_id(user_id, {"password_hash": hash_password(payload.new_password)})
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=user_id,
                actor_role="USER",
                action="PASSWORD_RESET",
                resource_type="user",
                resource_id=user_id,
            ).to_mongo()
        )

    def request_activation(self, payload: ResendActivationRequest) -> None:
        user_raw = self.user_repo.find_by_email(payload.email)
        if not user_raw or user_raw.get("is_verified"):
            return
        user_id = str(user_raw["_id"])
        raw_token = self.token_repo.create_token(
            user_id, purpose="account_activation", ttl_minutes=1440
        )
        send_mail(
            subject="OCFS Account Activation",
            message=f"Use the following token to activate your account: {raw_token}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_raw["email"]],
            fail_silently=True,
        )

    def activate_account(self, payload: AccountActivationRequest) -> None:
        token_doc = self.token_repo.consume_valid_token(
            payload.token, purpose="account_activation"
        )
        if not token_doc:
            raise ValidationError("Activation token is invalid or has expired.")
        user_id = str(token_doc["user_id"])
        self.user_repo.update_by_id(user_id, {"is_active": True, "is_verified": True})
        self.audit_repo.insert_one(
            AuditLogDocument(
                actor_id=user_id,
                actor_role="USER",
                action="ACCOUNT_ACTIVATED",
                resource_type="user",
                resource_id=user_id,
            ).to_mongo()
        )
