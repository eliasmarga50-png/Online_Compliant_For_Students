


from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.redirect_view, name="redirect"),
    path("home/", views.dashboard_home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
]