


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


@login_required
def dashboard(request):

    # SUPERADMIN
    if request.user.is_superuser:
        template = "dashboard/superadmin_dashboard.html"

    # ADMIN
    elif request.user.is_staff:
        template = "dashboard/admin_dashboard.html"

    # STUDENT
    else:
        template = "dashboard/student_dashboard.html"

    return render(request, template)


@login_required
def dashboard_home(request):
    return render(request, "dashboard/home.html")


def redirect_view(request):

    if request.user.is_authenticated:
        return redirect("dashboard:dashboard")

    return redirect("login")