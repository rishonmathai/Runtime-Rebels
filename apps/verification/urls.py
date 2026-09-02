from django.urls import path
from .views import VerifyDocumentView, VerificationHistoryView, ReviewQueueView

urlpatterns = [
    path('document/<uuid:pk>/verify/', VerifyDocumentView.as_view(), name='verify-document'),
    path('<uuid:pk>/action/', VerifyDocumentView.as_view(), name='verify-document-action'),
    path('document/<uuid:pk>/history/', VerificationHistoryView.as_view(), name='verification-history'),
    path('<uuid:pk>/history/', VerificationHistoryView.as_view(), name='verification-history-alt'),
    path('queue/', ReviewQueueView.as_view(), name='review-queue'),
    path('review-queue/', ReviewQueueView.as_view(), name='review-queue-alt'),
]
