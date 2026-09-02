from django.urls import path
from .views import CompareDocumentsView

urlpatterns = [
    path('compare/', CompareDocumentsView.as_view(), name='document-compare'),
]
