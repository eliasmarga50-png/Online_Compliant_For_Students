from rest_framework.views import APIView

from apps.users.profile_services import ProfileService
from apps.users.schemas import (
    AdminProfileUpdateRequest,
    ChangePasswordRequest,
    StudentProfileUpdateRequest,
)
from core.permissions import IsAuthenticatedUser
from core.responses import success_response
from core.validators import validate_schema


class ProfileView(APIView):
    """Retrieve or update the authenticated user's profile."""

    permission_classes = [IsAuthenticatedUser]

    def get(self, request):
        profile = ProfileService().get_profile(request.user.id)
        return success_response(data={"user": profile})

    def patch(self, request):
        service = ProfileService()
        if request.user.role == "STUDENT":
            payload = validate_schema(StudentProfileUpdateRequest, request.data)
            profile = service.update_student_profile(request.user.id, payload)
        else:
            payload = validate_schema(AdminProfileUpdateRequest, request.data)
            profile = service.update_admin_profile(request.user.id, payload)
        return success_response(data={"user": profile}, message="Profile updated successfully.")


class ChangePasswordView(APIView):
    """Allow an authenticated user to change their own password."""

    permission_classes = [IsAuthenticatedUser]

    def post(self, request):
        payload = validate_schema(ChangePasswordRequest, request.data)
        ProfileService().change_password(request.user.id, request.user.role, payload)
        return success_response(message="Password changed successfully.")
