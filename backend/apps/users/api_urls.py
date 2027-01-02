from django.urls import path

from apps.users.api_views import LoginView, StudentRegisterView

urlpatterns = [
    path("register/", StudentRegisterView.as_view(), name="api-auth-register"),
    path("login/", LoginView.as_view(), name="api-auth-login"),
]
