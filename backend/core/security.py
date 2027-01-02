import hashlib
import hmac
import secrets

from django.contrib.auth.hashers import check_password, make_password

from core.validators import validate_password_strength


def hash_password(raw_password: str) -> str:
    """Validate password strength and return a salted PBKDF2-SHA256 hash."""
    validate_password_strength(raw_password)
    return make_password(raw_password)


def verify_password(raw_password: str, encoded_hash: str) -> bool:
    """Verify a raw password against a stored PBKDF2 hash."""
    if not raw_password or not encoded_hash:
        return False
    return check_password(raw_password, encoded_hash)


def generate_secure_token(num_bytes: int = 32) -> str:
    """Generate a cryptographically secure URL-safe token."""
    return secrets.token_urlsafe(num_bytes)


def hash_token(raw_token: str) -> str:
    """Compute a deterministic SHA-256 hex digest for storing one-time tokens."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def constant_time_compare(val1: str, val2: str) -> bool:
    """Constant-time string comparison to prevent timing side-channels."""
    return hmac.compare_digest(val1.encode("utf-8"), val2.encode("utf-8"))
