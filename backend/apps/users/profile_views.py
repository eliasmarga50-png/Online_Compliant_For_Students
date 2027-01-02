from rest_framework.views import APIView

from apps.users.profile_services import ProfileService
from apps.users.schemas import StudentProfileUpdateRequest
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
        payload = validate_schema(StudentProfileUpdateRequest, request.data)
        profile = ProfileService().update_student_profile(request.user.id, payload)
        return success_response(data={"user": profile}, message="Profile updated successfully.")
