from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterCitizenView.as_view(), name='register-alias'),
    path('citizen/register/', views.RegisterCitizenView.as_view(), name='citizen-register'),
    path('enterprise/register/', views.RegisterEnterpriseView.as_view(), name='enterprise-register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('admin/login/', views.AdminLoginView.as_view(), name='admin-login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('token/refresh/', views.CustomTokenRefreshView.as_view(), name='token-refresh'),
    path('password-reset/', views.PasswordResetRequestView.as_view(), name='password-reset'),
    path('password-reset/confirm/', views.PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('google/', views.GoogleAuthView.as_view(), name='google-auth'),
]
