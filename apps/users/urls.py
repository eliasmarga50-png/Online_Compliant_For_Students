


from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'users'

urlpatterns = [
    path('', views.home, name='home'),

    # LOGIN (THIS FIXES YOUR ERROR)
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),

    # LOGOUT
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]