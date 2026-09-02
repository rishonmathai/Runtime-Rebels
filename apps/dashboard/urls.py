from django.urls import path
from .views import CitizenDashboardView, EnterpriseDashboardView, AdminDashboardView

urlpatterns = [
    path('citizen/', CitizenDashboardView.as_view(), name='citizen-dashboard'),
    path('enterprise/', EnterpriseDashboardView.as_view(), name='enterprise-dashboard'),
    path('admin/', AdminDashboardView.as_view(), name='admin-dashboard-alias'),
]
