import re
from typing import Any, TypeVar

from bson import ObjectId
from pydantic import BaseModel
from pydantic import ValidationError as PydanticValidationError

from core.exceptions import ValidationError

T = TypeVar("T", bound=BaseModel)

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def validate_schema[T: BaseModel](schema_cls: type[T], data: dict[str, Any]) -> T:
    """Validate an incoming dictionary against a Pydantic schema."""
    try:
        return schema_cls.model_validate(data)
    except PydanticValidationError as exc:
        errors = [
            {
                "field": ".".join(str(loc) for loc in err["loc"]),
                "message": err["msg"],
            }
            for err in exc.errors()
        ]
        raise ValidationError(
            message="Request validation failed.",
            details=errors,
        ) from exc


def validate_object_id(value: str, field_name: str = "id") -> ObjectId:
    """Validate and convert an ObjectId string, raising ValidationError on failure."""
    if not value or not ObjectId.is_valid(str(value)):
        raise ValidationError(
            message=f"Invalid {field_name}.",
            details=[
                {"field": field_name, "message": "Must be a valid 24-character hex ObjectId."}
            ],
        )
    return ObjectId(str(value))


def sanitize_text(value: str) -> str:
    """Normalize whitespace and strip null bytes from text input."""
    return value.replace("\x00", "").strip()


def validate_email_address(email: str) -> str:
    cleaned = sanitize_text(email).lower()
    if not EMAIL_REGEX.match(cleaned):
        raise ValidationError(
            message="Invalid email address format.",
            details=[{"field": "email", "message": "Enter a valid email address."}],
        )
    return cleaned


def validate_password_strength(password: str) -> str:
    """Enforce baseline password complexity rules."""
    errors = []
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    if not any(ch.isalpha() for ch in password):
        errors.append("Password must contain at least one letter.")
    if not any(ch.isdigit() for ch in password):
        errors.append("Password must contain at least one digit.")
    if errors:
        raise ValidationError(
            message="Password does not meet security requirements.",
            details=[{"field": "password", "message": msg} for msg in errors],
        )
    return password
