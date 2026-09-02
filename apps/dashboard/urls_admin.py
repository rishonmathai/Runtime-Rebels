from django.urls import path
from .views import AdminDashboardView, AdminMonitoringView, AdminSystemSettingsView

urlpatterns = [
    path('', AdminDashboardView.as_view(), name='admin-dashboard-root'),
    path('dashboard/', AdminDashboardView.as_view(), name='admin-dashboard'),
    path('monitoring/', AdminMonitoringView.as_view(), name='admin-monitoring'),
    path('settings/', AdminSystemSettingsView.as_view(), name='admin-settings'),
]
