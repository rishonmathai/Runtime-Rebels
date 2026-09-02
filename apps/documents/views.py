import hashlib
import logging
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.utils import timezone
from datetime import timedelta

logger = logging.getLogger(__name__)

from apps.common.permissions import IsAdmin
from .models import (
    Document, ExtractedField, DocumentComparison, ShareLink
)
from .serializers import (
    DocumentUploadSerializer, BulkUploadSerializer, DocumentListSerializer,
    DocumentDetailSerializer, ExtractedFieldSerializer, AddMissingFieldSerializer,
    UpdateFieldSerializer, CompareDocumentsRequestSerializer, ComparisonResultSerializer,
    ShareLinkCreateSerializer, ShareLinkSerializer, SharedDocumentSerializer
)
from .services import MinIOStorageService, ComparisonService
from .tasks import process_document_ocr, check_document_duplicates
from .permissions import CanAccessDocument
from .filters import DocumentFilter

class DocumentUploadView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = DocumentUploadSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        file_obj = serializer.validated_data['file']
        
        # Calculate file hash
        file_obj.seek(0)
        file_hash = hashlib.sha256(file_obj.read()).hexdigest()
        file_obj.seek(0)

        # Upload to MinIO
        storage_service = MinIOStorageService()
        object_name = storage_service.generate_object_name(file_obj.name)
        storage_service.upload_file(file_obj, object_name, file_obj.content_type)

        # Create Document record
        document = Document.objects.create(
            owner=request.user,
            original_filename=file_obj.name,
            stored_file_key=object_name,
            mime_type=file_obj.content_type,
            file_size=file_obj.size,
            file_hash=file_hash,
            document_type_id=serializer.validated_data.get('document_type_id'),
            category_id=serializer.validated_data.get('category_id'),
            document_number=serializer.validated_data.get('document_number', ''),
            expiry_date=serializer.validated_data.get('expiry_date'),
            issuing_authority=serializer.validated_data.get('issuing_authority', ''),
            notes=serializer.validated_data.get('notes', '')
        )

        # Execute OCR processing immediately for instant extraction
        try:
            process_document_ocr(document.id)
            try:
                check_document_duplicates.delay(document.id)
            except Exception:
                pass
        except Exception as e:
            logger.warning(f"OCR execution warning: {e}")

        # Reload document with extracted fields
        document.refresh_from_db()
        extracted_fields_data = ExtractedFieldSerializer(document.extracted_fields.all(), many=True).data
        raw_text = document.ocr_result.raw_text if hasattr(document, 'ocr_result') and document.ocr_result else ""

        return Response({
            'message': 'Document uploaded and analyzed successfully',
            'document_id': document.id,
            'status': document.status,
            'extracted_fields': extracted_fields_data,
            'raw_text': raw_text,
            'document': DocumentDetailSerializer(document, context={'request': request}).data
        }, status=status.HTTP_201_CREATED)

class BulkDocumentUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = BulkUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        files = serializer.validated_data['files']
        category_id = serializer.validated_data.get('category_id')
        assigned_to_id = serializer.validated_data.get('assigned_to')

        storage_service = MinIOStorageService()
        document_ids = []

        for file_obj in files:
            file_obj.seek(0)
            file_hash = hashlib.sha256(file_obj.read()).hexdigest()
            file_obj.seek(0)

            object_name = storage_service.generate_object_name(file_obj.name)
            storage_service.upload_file(file_obj, object_name, file_obj.content_type)

            doc = Document.objects.create(
                owner=request.user,
                original_filename=file_obj.name,
                stored_file_key=object_name,
                mime_type=file_obj.content_type,
                file_size=file_obj.size,
                file_hash=file_hash,
                category_id=category_id,
                assigned_to_id=assigned_to_id
            )
            document_ids.append(doc.id)
            try:
                process_document_ocr.delay(doc.id)
                check_document_duplicates.delay(doc.id)
            except Exception:
                try:
                    process_document_ocr(doc.id)
                    check_document_duplicates(doc.id)
                except Exception:
                    pass

        return Response({
            'message': f'{len(files)} documents uploaded successfully',
            'document_ids': document_ids
        }, status=status.HTTP_201_CREATED)

class DocumentListView(generics.ListAPIView):
    serializer_class = DocumentListSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = DocumentFilter
    search_fields = ['original_filename']
    ordering_fields = ['created_at', 'original_filename', 'file_size']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Document.objects.all()
        
        # Enterprise users can see org docs
        if hasattr(user, 'org_memberships') and user.org_memberships.exists():
            org_ids = user.org_memberships.values_list('organization_id', flat=True)
            return Document.objects.filter(organization_id__in=org_ids) | Document.objects.filter(owner=user)
        
        # Regular citizens see own docs
        return Document.objects.filter(owner=user)

class DocumentDetailView(generics.RetrieveDestroyAPIView):
    queryset = Document.objects.all()
    serializer_class = DocumentDetailSerializer
    permission_classes = [IsAuthenticated, CanAccessDocument]

    def perform_destroy(self, instance):
        instance.delete() # Soft delete handled by SoftDeleteModel

class DocumentStatusView(generics.RetrieveAPIView):
    queryset = Document.objects.all()
    permission_classes = [IsAuthenticated, CanAccessDocument]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        return Response({
            'id': instance.id,
            'status': instance.status
        })

class ExtractedFieldListView(generics.ListAPIView):
    serializer_class = ExtractedFieldSerializer
    permission_classes = [IsAuthenticated, CanAccessDocument]

    def get_queryset(self):
        document_id = self.kwargs['document_id']
        return ExtractedField.objects.filter(document_id=document_id)

class AddMissingFieldView(generics.CreateAPIView):
    serializer_class = AddMissingFieldSerializer
    permission_classes = [IsAuthenticated, CanAccessDocument]

    def perform_create(self, serializer):
        document = get_object_or_404(Document, id=self.kwargs['document_id'])
        self.check_object_permissions(self.request, document)
        serializer.save(document=document)

class UpdateExtractedFieldView(generics.UpdateAPIView):
    queryset = ExtractedField.objects.all()
    serializer_class = UpdateFieldSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        obj = super().get_object()
        self.check_object_permissions(self.request, obj.document)
        return obj

class MarkFieldReviewedView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):
        field = get_object_or_404(ExtractedField, pk=pk)
        self.check_object_permissions(self.request, field.document)
        
        field.is_reviewed = True
        if field.review_status == 'PENDING':
            field.review_status = 'CONFIRMED'
        field.save()
        return Response({'status': 'reviewed'})

class CompareDocumentsView(generics.CreateAPIView):
    serializer_class = CompareDocumentsRequestSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        doc_ids = serializer.validated_data['document_ids']
        comparison_service = ComparisonService()
        result = comparison_service.compare_documents(doc_ids, request.user)
        
        result_serializer = ComparisonResultSerializer(result)
        return Response(result_serializer.data, status=status.HTTP_201_CREATED)

class ShareLinkCreateView(generics.CreateAPIView):
    serializer_class = ShareLinkCreateSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        doc_id = serializer.validated_data['document_id']
        document = get_object_or_404(Document, id=doc_id)
        self.check_object_permissions(self.request, document)

        expires_in = serializer.validated_data['expires_in_hours']
        expires_at = timezone.now() + timedelta(hours=expires_in)

        share_link = ShareLink.objects.create(
            document=document,
            created_by=request.user,
            expires_at=expires_at
        )

        return Response(
            ShareLinkSerializer(share_link, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )

class ShareLinkRevokeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk, *args, **kwargs):
        share_link = get_object_or_404(ShareLink, pk=pk)
        if share_link.created_by != request.user and not request.user.is_staff:
            return Response(status=status.HTTP_403_FORBIDDEN)
        
        share_link.is_revoked = True
        share_link.save()
        return Response({'status': 'revoked'})

class SharedDocumentAccessView(generics.RetrieveAPIView):
    serializer_class = SharedDocumentSerializer
    permission_classes = [AllowAny]
    lookup_field = 'token'

    def get_object(self):
        token = self.kwargs['token']
        share_link = get_object_or_404(ShareLink, token=token)
        
        if not share_link.is_valid:
            from django.http import Http404
            raise Http404("Link has expired or been revoked")
            
        share_link.access_count += 1
        share_link.save(update_fields=['access_count'])
        return share_link.document

class DocumentDownloadView(APIView):
    permission_classes = [IsAuthenticated, CanAccessDocument]

    def get(self, request, pk, *args, **kwargs):
        document = get_object_or_404(Document, pk=pk)
        self.check_object_permissions(self.request, document)

        storage_service = MinIOStorageService()
        url = storage_service.get_presigned_url(document.stored_file_key)
        return Response({'download_url': url})

class AdminDocumentListView(generics.ListAPIView):
    queryset = Document.objects.all()
    serializer_class = DocumentListSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = DocumentFilter
    search_fields = ['original_filename']
    ordering_fields = ['created_at', 'original_filename', 'file_size']
    ordering = ['-created_at']
