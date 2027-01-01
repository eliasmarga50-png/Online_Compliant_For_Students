


from django.http import HttpResponseForbidden


def student_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.role != "STUDENT":
            return HttpResponseForbidden("Students only")
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.role not in ["ADMIN", "SUPERADMIN"]:
            return HttpResponseForbidden("Admins only")
        return view_func(request, *args, **kwargs)
    return wrapper