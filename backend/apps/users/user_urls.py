from django.urls import path

from apps.users.profile_views import ChangePasswordView, ProfileView

urlpatterns = [
    path("me/", ProfileView.as_view(), name="api-users-me"),
    path("me/change-password/", ChangePasswordView.as_view(), name="api-users-change-password"),
]
