from django.urls import path

from apps.users.api_views import (
    ActivateAccountView,
    LoginView,
    LogoutView,
    PasswordResetConfirmView,
    PasswordResetView,
    RefreshTokenView,
    ResendActivationView,
    StudentRegisterView,
)

urlpatterns = [
    path("register/", StudentRegisterView.as_view(), name="api-auth-register"),
    path("login/", LoginView.as_view(), name="api-auth-login"),
    path("refresh/", RefreshTokenView.as_view(), name="api-auth-refresh"),
    path("logout/", LogoutView.as_view(), name="api-auth-logout"),
    path("password-reset/", PasswordResetView.as_view(), name="api-auth-password-reset"),
    path(
        "password-reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="api-auth-password-reset-confirm",
    ),
    path("activate/", ActivateAccountView.as_view(), name="api-auth-activate"),
    path("activate/resend/", ResendActivationView.as_view(), name="api-auth-activate-resend"),
]
