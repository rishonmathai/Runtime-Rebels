from django.urls import path
from .views import AdminDocumentListView

urlpatterns = [
    path('', AdminDocumentListView.as_view(), name='admin-document-list'),
]
