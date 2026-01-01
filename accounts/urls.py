# accounts/urls.py
from django.urls import path
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from django.views.generic import TemplateView
from . import views
from .views import (
    UserViewSet, 
    RoleViewSet,
    RegisterView,
    LoginView,
    ProfileView,
    CustomerDashboardView,
    ManagerDashboardView,
    ShopkeeperDashboardView,
    AdminDashboardView
)
app_name = "accounts"
router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'roles', RoleViewSet)

urlpatterns = [
    # API Endpoints
    path('api/auth/register/', RegisterView.as_view(), name='api-register'),
    path('api/auth/login/', LoginView.as_view(), name='api-login'),
    path('api/auth/profile/', ProfileView.as_view(), name='api-profile'),
    
    # Template Views
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_redirect, name='dashboard-redirect'),
    
    # Dashboards
    path('dashboard/customer/', CustomerDashboardView.as_view(), name='customer-dashboard'),
    path('dashboard/manager/', ManagerDashboardView.as_view(), name='manager-dashboard'),
    path('dashboard/shopkeeper/', ShopkeeperDashboardView.as_view(), name='shopkeeper-dashboard'),
    path('dashboard/admin/', AdminDashboardView.as_view(), name='admin-dashboard'),
     path('profile/', views.profile_view, name='profile'),
     path('profile/update/', views.profile_update_view, name='profile_update'),

    
    # Access Denied
    path('access-denied/', TemplateView.as_view(template_name='accounts/access_denied.html'), name='access-denied'),
      # Add password change URLs
    path('password-change/', 
         auth_views.PasswordChangeView.as_view(
             template_name='accounts/password_change.html',
             success_url='/accounts/password-change/done/'
         ), 
         name='password_change'),
    
    path('password-change/done/', 
         auth_views.PasswordChangeDoneView.as_view(
             template_name='accounts/password_change_done.html'
         ), 
         name='password_change_done'),
] + router.urls