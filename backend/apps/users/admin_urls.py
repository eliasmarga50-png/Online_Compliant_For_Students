from django.urls import path

from apps.users.admin_views import (
    AdminUserActivateView,
    AdminUserDetailView,
    AdminUserListCreateView,
    AdminUserSuspendView,
    AdminUserUnsuspendView,
)

urlpatterns = [
    path("users/", AdminUserListCreateView.as_view(), name="api-admin-users"),
    path("users/<str:user_id>/", AdminUserDetailView.as_view(), name="api-admin-user-detail"),
    path(
        "users/<str:user_id>/suspend/",
        AdminUserSuspendView.as_view(),
        name="api-admin-user-suspend",
    ),
    path(
        "users/<str:user_id>/unsuspend/",
        AdminUserUnsuspendView.as_view(),
        name="api-admin-user-unsuspend",
    ),
    path(
        "users/<str:user_id>/activate/",
        AdminUserActivateView.as_view(),
        name="api-admin-user-activate",
    ),
]
