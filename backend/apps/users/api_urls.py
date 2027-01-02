from django.urls import path

from apps.users.api_views import StudentRegisterView

urlpatterns = [
    path("register/", StudentRegisterView.as_view(), name="api-auth-register"),
]
