from rest_framework.views import APIView

from apps.users.admin_services import UserAdminService
from apps.users.schemas import (
    AdminCreateUserRequest,
    AdminUpdateUserRequest,
    SuspendUserRequest,
)
from core.pagination import parse_pagination_params
from core.permissions import IsSuperAdmin
from core.responses import created_response, paginated_response, success_response
from core.validators import validate_schema


class AdminUserListCreateView(APIView):
    """List all users or provision a new account (Superadmin only)."""

    permission_classes = [IsSuperAdmin]

    def get(self, request):
        params = parse_pagination_params(request.query_params)
        result = UserAdminService().list_users(
            page=params.page,
            page_size=params.page_size,
            role=request.query_params.get("role"),
            department_id=request.query_params.get("department_id"),
            is_suspended=request.query_params.get("is_suspended"),
            search=request.query_params.get("search"),
        )
        return paginated_response(**result)

    def post(self, request):
        payload = validate_schema(AdminCreateUserRequest, request.data)
        user = UserAdminService().create_user(payload, request.user.id, request.user.role)
        return created_response(data={"user": user}, message="User account created successfully.")


class AdminUserDetailView(APIView):
    """Retrieve or update a user account (Superadmin only)."""

    permission_classes = [IsSuperAdmin]

    def get(self, request, user_id):
        user = UserAdminService().get_user(user_id)
        return success_response(data={"user": user})

    def patch(self, request, user_id):
        payload = validate_schema(AdminUpdateUserRequest, request.data)
        user = UserAdminService().update_user(user_id, payload, request.user.id, request.user.role)
        return success_response(data={"user": user}, message="User updated successfully.")


class AdminUserSuspendView(APIView):
    """Suspend a user account (Superadmin only)."""

    permission_classes = [IsSuperAdmin]

    def post(self, request, user_id):
        payload = validate_schema(SuspendUserRequest, request.data)
        user = UserAdminService().suspend_user(
            user_id, payload.reason, request.user.id, request.user.role
        )
        return success_response(data={"user": user}, message="User account suspended.")


class AdminUserUnsuspendView(APIView):
    """Restore a suspended user account (Superadmin only)."""

    permission_classes = [IsSuperAdmin]

    def post(self, request, user_id):
        user = UserAdminService().unsuspend_user(user_id, request.user.id, request.user.role)
        return success_response(data={"user": user}, message="User account unsuspended.")


class AdminUserActivateView(APIView):
    """Activate a user account (Superadmin only)."""

    permission_classes = [IsSuperAdmin]

    def post(self, request, user_id):
        user = UserAdminService().activate_user(user_id, request.user.id, request.user.role)
        return success_response(data={"user": user}, message="User account activated.")
