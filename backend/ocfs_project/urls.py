from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from .views import api_health, db_health

urlpatterns = [
    path('admin/', admin.site.urls),

    # API v1
    path('api/v1/health/', api_health, name='api-health'),
    path('api/v1/health/db/', db_health, name='api-health-db'),
    path('api/v1/auth/', include('apps.users.api_urls')),
    path('api/v1/users/', include('apps.users.user_urls')),
    path('api/v1/admin/', include('apps.users.admin_urls')),
    path('api/v1/schema/', SpectacularAPIView.as_view(), name='api-schema'),
    path('api/v1/docs/', SpectacularSwaggerView.as_view(url_name='api-schema'), name='api-docs'),

    # Legacy template routes (preserved during migration)
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    path('accounts/', include('apps.users.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
    path('complaints/', include('apps.complaints.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('reports/', include('apps.reports.urls')),
]
