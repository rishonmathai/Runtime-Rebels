from django.urls import path
from . import views

urlpatterns = [
    path('', views.AdminEnterpriseListView.as_view(), name='admin-enterprise-list'),
    path('<uuid:pk>/', views.AdminEnterpriseDetailView.as_view(), name='admin-enterprise-detail'),
    path('<uuid:pk>/activate/', views.AdminEnterpriseActivateView.as_view(), name='admin-enterprise-activate'),
    path('<uuid:pk>/suspend/', views.AdminEnterpriseSuspendView.as_view(), name='admin-enterprise-suspend'),
]
