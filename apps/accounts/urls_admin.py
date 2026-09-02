from django.urls import path
from . import views

urlpatterns = [
    path('', views.AdminUserListView.as_view(), name='admin-user-list'),
    path('<uuid:pk>/', views.AdminUserDetailView.as_view(), name='admin-user-detail'),
    path('<uuid:pk>/activate/', views.AdminUserActivateView.as_view(), name='admin-user-activate'),
    path('<uuid:pk>/suspend/', views.AdminUserSuspendView.as_view(), name='admin-user-suspend'),
]
