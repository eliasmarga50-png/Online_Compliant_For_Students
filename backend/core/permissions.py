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


def check_department_scope(user, target_department_id: str | None) -> bool:
    """Return True if user is SUPERADMIN or an ADMIN belonging to target_department_id."""
    role = getattr(user, "role", None)
    if role == "SUPERADMIN":
        return True
    if role == "ADMIN":
        user_dept = getattr(user, "department_id", None)
        return bool(user_dept and target_department_id and str(user_dept) == str(target_department_id))
    return False


def resolve_department_filter(user, requested_department_id: str | None = None) -> str | None:
    """Enforce department scoping for ADMIN queries while allowing SUPERADMIN filtering."""
    role = getattr(user, "role", None)
    if role == "SUPERADMIN":
        return requested_department_id
    if role == "ADMIN":
        return getattr(user, "department_id", None)
    return None


class IsDepartmentScopedAdmin(IsAdminOrSuperAdmin):
    """Object-level permission enforcing department scoping for ADMINs."""

    message = "You do not have access to resources outside your department."

    def has_object_permission(self, request, view, obj) -> bool:
        dept_id = obj.get("department_id") if isinstance(obj, dict) else getattr(obj, "department_id", None)
        return check_department_scope(request.user, dept_id)
