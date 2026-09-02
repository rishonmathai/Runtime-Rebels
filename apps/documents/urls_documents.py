from django.urls import path
from .views import (
    DocumentUploadView, BulkDocumentUploadView, DocumentListView,
    DocumentDetailView, DocumentStatusView, ExtractedFieldListView,
    AddMissingFieldView, UpdateExtractedFieldView, MarkFieldReviewedView,
    DocumentDownloadView
)

urlpatterns = [
    path('', DocumentListView.as_view(), name='document-list'),
    path('upload/', DocumentUploadView.as_view(), name='document-upload'),
    path('bulk-upload/', BulkDocumentUploadView.as_view(), name='document-bulk-upload'),
    path('<uuid:pk>/', DocumentDetailView.as_view(), name='document-detail'),
    path('<uuid:pk>/status/', DocumentStatusView.as_view(), name='document-status'),
    path('<uuid:pk>/download/', DocumentDownloadView.as_view(), name='document-download'),
    
    path('<uuid:document_id>/fields/', ExtractedFieldListView.as_view(), name='document-fields'),
    path('<uuid:document_id>/fields/add/', AddMissingFieldView.as_view(), name='document-field-add'),
    path('fields/<uuid:pk>/', UpdateExtractedFieldView.as_view(), name='field-update'),
    path('fields/<uuid:pk>/review/', MarkFieldReviewedView.as_view(), name='field-review'),
]
