import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from django.conf import settings

from core.exceptions import AuthenticationError


def _issue_token(
    user_id: str,
    role: str,
    token_type: str,
    expires_delta: timedelta,
    department_id: str | None = None,
) -> str:
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "role": role,
        "department_id": department_id,
        "type": token_type,
        "jti": str(uuid.uuid4()),
        "iat": now,
        "exp": now + expires_delta,
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_access_token(user_id: str, role: str, department_id: str | None = None) -> str:
    return _issue_token(
        user_id=user_id,
        role=role,
        token_type="access",
        expires_delta=timedelta(minutes=settings.JWT_ACCESS_TOKEN_MINUTES),
        department_id=department_id,
    )


def create_refresh_token(user_id: str, role: str, department_id: str | None = None) -> str:
    return _issue_token(
        user_id=user_id,
        role=role,
        token_type="refresh",
        expires_delta=timedelta(days=settings.JWT_REFRESH_TOKEN_DAYS),
        department_id=department_id,
    )


def create_token_pair(user_id: str, role: str, department_id: str | None = None) -> dict[str, str]:
    return {
        "access": create_access_token(user_id, role, department_id),
        "refresh": create_refresh_token(user_id, role, department_id),
    }


def decode_token(token: str, expected_type: str | None = None) -> dict[str, Any]:
    """Decode and validate a JWT token, raising AuthenticationError on failure."""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError as exc:
        raise AuthenticationError("Token has expired.") from exc
    except jwt.InvalidTokenError as exc:
        raise AuthenticationError("Invalid authentication token.") from exc

    if expected_type and payload.get("type") != expected_type:
        raise AuthenticationError(f"Expected {expected_type} token.")
    return payload
