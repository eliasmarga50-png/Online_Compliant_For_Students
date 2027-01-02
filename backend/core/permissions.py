from rest_framework.permissions import BasePermission


class IsAuthenticatedUser(BasePermission):
    """Ensure request.user is an authenticated, active, non-suspended MongoUser."""

    message = "Authentication is required."

    def has_permission(self, request, view) -> bool:
        user = getattr(request, "user", None)
        return bool(
            user
            and getattr(user, "is_authenticated", False)
            and getattr(user, "is_active", False)
            and not getattr(user, "is_suspended", False)
        )


class HasRole(IsAuthenticatedUser):
    """Base permission class checking request.user.role against allowed_roles."""

    allowed_roles: tuple[str, ...] = ()
    message = "You do not have the required role to perform this action."

    def has_permission(self, request, view) -> bool:
        if not super().has_permission(request, view):
            return False
        return getattr(request.user, "role", None) in self.allowed_roles


class IsStudent(HasRole):
    allowed_roles = ("STUDENT",)
    message = "Student access required."


class IsAdminOrSuperAdmin(HasRole):
    allowed_roles = ("ADMIN", "SUPERADMIN")
    message = "Administrator access required."


class IsSuperAdmin(HasRole):
    allowed_roles = ("SUPERADMIN",)
    message = "Superadministrator access required."
