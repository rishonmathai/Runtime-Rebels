from django.urls import path
from . import views

urlpatterns = [
    path('', views.OrganizationDetailView.as_view(), name='org-detail'),
    path('members/', views.OrganizationMemberListView.as_view(), name='org-members'),
    path('members/<uuid:pk>/', views.OrganizationMemberDetailView.as_view(), name='org-member-detail'),
    path('required-documents/', views.RequiredDocumentChecklistView.as_view(), name='org-required-docs'),
]
