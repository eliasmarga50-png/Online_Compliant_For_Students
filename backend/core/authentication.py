from dataclasses import dataclass
from typing import Any

from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from apps.users.documents import UserDocument
from apps.users.repositories import UserRepository
from core.exceptions import AuthenticationError
from core.jwt_service import decode_token


@dataclass
class MongoUser:
    """Authenticated principal hydrated from MongoDB for DRF request.user."""

    id: str
    username: str
    email: str
    role: str
    full_name: str
    department_id: str | None
    student_id: str | None
    is_active: bool
    is_suspended: bool
    raw: UserDocument

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    @property
    def is_staff(self) -> bool:
        return self.role in {"ADMIN", "SUPERADMIN"}

    @property
    def is_superuser(self) -> bool:
        return self.role == "SUPERADMIN"


class MongoJWTAuthentication(BaseAuthentication):
    """DRF authentication class validating Bearer JWT access tokens against MongoDB."""

    keyword = "Bearer"

    def authenticate(self, request) -> tuple[MongoUser, dict[str, Any]] | None:
        auth_header = request.headers.get("Authorization", "")
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            raise AuthenticationFailed("Invalid Authorization header format. Expected Bearer token.")

        token = parts[1]
        try:
            payload = decode_token(token, expected_type="access")
        except AuthenticationError as exc:
            raise AuthenticationFailed(exc.message) from exc

        user_id = payload.get("sub")
        if not user_id:
            raise AuthenticationFailed("Token missing subject claim.")

        user_raw = UserRepository().find_by_id(user_id)
        if not user_raw:
            raise AuthenticationFailed("User account no longer exists.")

        user_doc = UserDocument.from_mongo(user_raw)
        if user_doc.is_suspended:
            raise AuthenticationFailed("Account is suspended.")
        if not user_doc.is_active:
            raise AuthenticationFailed("Account is inactive.")

        principal = MongoUser(
            id=user_doc.id,
            username=user_doc.username,
            email=user_doc.email,
            role=str(user_doc.role),
            full_name=user_doc.full_name,
            department_id=user_doc.department_id,
            student_id=user_doc.student_id,
            is_active=user_doc.is_active,
            is_suspended=user_doc.is_suspended,
            raw=user_doc,
        )
        return principal, payload

    def authenticate_header(self, request) -> str:
        return self.keyword
