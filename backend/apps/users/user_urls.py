from django.urls import path

from apps.users.profile_views import ProfileView

urlpatterns = [
    path("me/", ProfileView.as_view(), name="api-users-me"),
]
