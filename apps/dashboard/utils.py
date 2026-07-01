


from django.contrib.auth.models import Group


def in_group(user, group_name):
    return user.groups.filter(name=group_name).exists()


def is_student(user):
    return user.is_authenticated and (
        in_group(user, "Student") or
        (not user.is_staff and not user.is_superuser)
    )


def is_admin(user):
    return user.is_authenticated and (
        in_group(user, "Admin") or
        (user.is_staff and not user.is_superuser)
    )


def is_superadmin(user):
    return user.is_authenticated and user.is_superuser