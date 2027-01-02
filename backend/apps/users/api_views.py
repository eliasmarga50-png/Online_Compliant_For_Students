from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView

from apps.users.schemas import LoginRequest, RefreshTokenRequest, StudentRegisterRequest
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
