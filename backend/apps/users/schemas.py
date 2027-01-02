from pydantic import BaseModel, Field, field_validator

from core.validators import sanitize_text, validate_email_address, validate_password_strength


class StudentRegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    student_id: str = Field(min_length=3, max_length=50)
    department_id: str | None = None
    department_name: str | None = Field(default=None, max_length=120)
    year: int | None = Field(default=None, ge=1, le=8)
    phone: str | None = Field(default=None, max_length=30)

    @field_validator("username", "full_name", "student_id")
    @classmethod
    def clean_strings(cls, value: str) -> str:
        return sanitize_text(value)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return validate_email_address(value)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return validate_password_strength(value)


class LoginRequest(BaseModel):
    identifier: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("identifier")
    @classmethod
    def clean_identifier(cls, value: str) -> str:
        return sanitize_text(value)


class RefreshTokenRequest(BaseModel):
    refresh: str = Field(min_length=10)


class PasswordResetRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return validate_email_address(value)


class PasswordResetConfirmRequest(BaseModel):
    token: str = Field(min_length=10)
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return validate_password_strength(value)


class AccountActivationRequest(BaseModel):
    token: str = Field(min_length=10)


class ResendActivationRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return validate_email_address(value)


class SuspendUserRequest(BaseModel):
    reason: str = Field(default="Policy violation", min_length=3, max_length=500)

    @field_validator("reason")
    @classmethod
    def clean_reason(cls, value: str) -> str:
        return sanitize_text(value)


class NotificationPreferencesUpdate(BaseModel):
    email_enabled: bool | None = None
    in_app_enabled: bool | None = None
    status_updates: bool | None = None
    new_messages: bool | None = None
    escalations: bool | None = None


class StudentProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    department_id: str | None = None
    department_name: str | None = Field(default=None, max_length=120)
    year: int | None = Field(default=None, ge=1, le=8)
    phone: str | None = Field(default=None, max_length=30)
    notification_preferences: NotificationPreferencesUpdate | None = None

    @field_validator("full_name")
    @classmethod
    def clean_full_name(cls, value: str | None) -> str | None:
        return sanitize_text(value) if value is not None else None


class AdminProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    notification_preferences: NotificationPreferencesUpdate | None = None

    @field_validator("full_name")
    @classmethod
    def clean_full_name(cls, value: str | None) -> str | None:
        return sanitize_text(value) if value is not None else None


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return validate_password_strength(value)


class AdminCreateUserRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    role: str = Field(default="ADMIN")
    department_id: str | None = None
    department_name: str | None = Field(default=None, max_length=120)
    student_id: str | None = Field(default=None, max_length=50)

    @field_validator("username", "full_name")
    @classmethod
    def clean_strings(cls, value: str) -> str:
        return sanitize_text(value)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return validate_email_address(value)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return validate_password_strength(value)

    @field_validator("role")
    @classmethod
    def validate_role(cls, value: str) -> str:
        upper = value.strip().upper()
        if upper not in {"STUDENT", "ADMIN", "SUPERADMIN"}:
            raise ValueError("Role must be STUDENT, ADMIN, or SUPERADMIN.")
        return upper


class AdminUpdateUserRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    role: str | None = None
    department_id: str | None = None
    department_name: str | None = Field(default=None, max_length=120)
    is_active: bool | None = None

    @field_validator("role")
    @classmethod
    def validate_role(cls, value: str | None) -> str | None:
        if value is None:
            return None
        upper = value.strip().upper()
        if upper not in {"STUDENT", "ADMIN", "SUPERADMIN"}:
            raise ValueError("Role must be STUDENT, ADMIN, or SUPERADMIN.")
        return upper
