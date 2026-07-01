


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Notification
from .services import NotificationService


@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).order_by("-created_at")

    return render(request, "notifications/notification_list.html", {
        "notifications": notifications
    })


@login_required
def mark_notifications_read(request):
    NotificationService.mark_all_as_read(request.user)
    return redirect("notifications:list")