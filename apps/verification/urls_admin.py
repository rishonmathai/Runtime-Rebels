
from django.urls import path
from .views import AdminApplicationListView, AdminApplicationActionView, AdminHITLQueueView, AdminHITLQueueDetailView, AdminValidationDashboardView

urlpatterns = [
    path('applications/', AdminApplicationListView.as_view(), name='admin-applications'),
    path('applications/<uuid:pk>/action/', AdminApplicationActionView.as_view(), name='admin-application-action'),
    path('hitl/', AdminHITLQueueView.as_view(), name='admin-hitl'),
    path('hitl/<uuid:pk>/', AdminHITLQueueDetailView.as_view(), name='admin-hitl-detail'),
    path('dashboard/', AdminValidationDashboardView.as_view(), name='admin-validation-dashboard'),
]
