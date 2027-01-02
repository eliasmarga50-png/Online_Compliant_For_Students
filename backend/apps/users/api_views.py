from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView

from apps.users.schemas import (
    AccountActivationRequest,
    LoginRequest,
    PasswordResetConfirmRequest,
    PasswordResetRequest,
    RefreshTokenRequest,
    ResendActivationRequest,
    StudentRegisterRequest,
)
from apps.users.services import AuthService
from core.responses import created_response, success_response
from core.validators import validate_schema


class StudentRegisterView(APIView):
    """Register a new university student account."""

    permission_classes = [AllowAny]

    def post(self, request):
        payload = validate_schema(StudentRegisterRequest, request.data)
        ip_address = request.META.get("REMOTE_ADDR")
        user_data = AuthService().register_student(payload, ip_address=ip_address)
        return created_response(
            data={"user": user_data},
            message="Student account registered successfully.",
        )


class LoginView(APIView):
    """Authenticate user credentials and issue JWT access and refresh tokens."""

    permission_classes = [AllowAny]

    def post(self, request):
        payload = validate_schema(LoginRequest, request.data)
        ip_address = request.META.get("REMOTE_ADDR")
        result = AuthService().login(payload, ip_address=ip_address)
        return success_response(data=result, message="Login successful.")


class RefreshTokenView(APIView):
    """Rotate a valid refresh token for a new access/refresh token pair."""

    permission_classes = [AllowAny]

    def post(self, request):
        payload = validate_schema(RefreshTokenRequest, request.data)
        result = AuthService().refresh_tokens(payload)
        return success_response(data=result, message="Tokens refreshed successfully.")


class LogoutView(APIView):
    """Revoke the user's refresh token on logout."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        payload = validate_schema(RefreshTokenRequest, request.data)
        AuthService().logout(payload, actor_id=request.user.id, actor_role=request.user.role)
        return success_response(message="Logged out successfully.")


class PasswordResetView(APIView):
    """Initiate a password reset email if the account exists."""

    permission_classes = [AllowAny]

    def post(self, request):
        payload = validate_schema(PasswordResetRequest, request.data)
        AuthService().request_password_reset(payload)
        return success_response(
            message="If an account with that email exists, a password reset link has been sent."
        )


class PasswordResetConfirmView(APIView):
    """Complete a password reset using a valid one-time token."""

    permission_classes = [AllowAny]

    def post(self, request):
        payload = validate_schema(PasswordResetConfirmRequest, request.data)
        AuthService().confirm_password_reset(payload)
        return success_response(message="Password has been reset successfully.")


class ActivateAccountView(APIView):
    """Activate a user account using a valid activation token."""

    permission_classes = [AllowAny]

    def post(self, request):
        payload = validate_schema(AccountActivationRequest, request.data)
        AuthService().activate_account(payload)
        return success_response(message="Account activated successfully.")


class ResendActivationView(APIView):
    """Resend an account activation token to an unverified email."""

    permission_classes = [AllowAny]

    def post(self, request):
        payload = validate_schema(ResendActivationRequest, request.data)
        AuthService().request_activation(payload)
        return success_response(
            message="If the account is eligible, an activation link has been sent."
        )
