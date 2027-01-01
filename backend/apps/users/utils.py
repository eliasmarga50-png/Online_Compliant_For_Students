


def is_student(user):
    return user.role == 'student'


def is_admin(user):
    return user.role == 'admin'


def is_superadmin(user):
    return user.role == 'superadmin'