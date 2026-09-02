from rest_framework import serializers
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import (
    DocumentCategory, DocumentType, Document, OCRResult,
    ExtractedField, DocumentComparison, ShareLink
)
from apps.accounts.models import User
from apps.organizations.models import Organization

class DocumentCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentCategory
        fields = ['id', 'name', 'description', 'is_active', 'created_at']

class DocumentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentType
        fields = ['id', 'category', 'name', 'description', 'is_active', 'created_at']

class DocumentUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    document_type_id = serializers.UUIDField(required=False, allow_null=True)
    category_id = serializers.UUIDField(required=False, allow_null=True)
    document_number = serializers.CharField(max_length=100, required=False, allow_blank=True)
    expiry_date = serializers.DateField(required=False, allow_null=True)
    issuing_authority = serializers.CharField(max_length=255, required=False, allow_blank=True)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_file(self, value):
        MAX_SIZE = 10 * 1024 * 1024
        if value.size > MAX_SIZE:
            raise serializers.ValidationError("File size must be under 10MB.")

        allowed_extensions = ['pdf', 'jpg', 'jpeg', 'png']
        allowed_content_types = ['application/pdf', 'image/jpeg', 'image/png']
        
        import os
        ext = os.path.splitext(value.name)[1].lower().strip('.')
        if ext not in allowed_extensions:
            raise serializers.ValidationError(f"Invalid file extension. Allowed: {allowed_extensions}")

        if value.content_type not in allowed_content_types:
            raise serializers.ValidationError(f"Invalid content type. Allowed: {allowed_content_types}")

        return value

class BulkUploadSerializer(serializers.Serializer):
    files = serializers.ListField(
        child=serializers.FileField(),
        allow_empty=False
    )
    category_id = serializers.UUIDField(required=False, allow_null=True)
    assigned_to = serializers.UUIDField(required=False, allow_null=True)

class DocumentListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    type_name = serializers.CharField(source='document_type.name', read_only=True)
    owner_name = serializers.CharField(source='owner.get_full_name', read_only=True)

    class Meta:
        model = Document
        fields = [
            'id', 'original_filename', 'category_name', 'type_name', 
            'status', 'file_size', 'owner_name', 'created_at', 
            'expiry_date', 'document_number'
        ]

class ExtractedFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExtractedField
        fields = '__all__'

class DocumentDetailSerializer(serializers.ModelSerializer):
    extracted_fields = ExtractedFieldSerializer(many=True, read_only=True)
    ocr_status = serializers.SerializerMethodField()
    raw_ocr_text = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = '__all__'

    def get_ocr_status(self, obj):
        if hasattr(obj, 'ocr_result') and obj.ocr_result:
            return "COMPLETED" if obj.ocr_result.structured_data else "FAILED"
        return "PENDING"

    def get_raw_ocr_text(self, obj):
        if hasattr(obj, 'ocr_result') and obj.ocr_result:
            return obj.ocr_result.raw_text or ""
        return ""

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.stored_file_key:
            if request:
                return request.build_absolute_uri(f"/media/{obj.stored_file_key}")
            return f"/media/{obj.stored_file_key}"
        return ""

class AddMissingFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExtractedField
        fields = ['field_name', 'field_value']

    def create(self, validated_data):
        validated_data['source'] = 'MANUAL'
        return super().create(validated_data)

class UpdateFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExtractedField
        fields = ['field_value']

    def update(self, instance, validated_data):
        if not instance.original_value and instance.field_value != validated_data.get('field_value'):
            instance.original_value = instance.field_value
        
        instance.field_value = validated_data.get('field_value', instance.field_value)
        instance.review_status = 'EDITED'
        instance.is_reviewed = True
        instance.save()
        return instance

class CompareDocumentsRequestSerializer(serializers.Serializer):
    document_ids = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=2,
        max_length=4
    )

    def validate_document_ids(self, value):
        user = self.context['request'].user
        docs = Document.objects.filter(id__in=value)
        if docs.count() != len(value):
            raise serializers.ValidationError("One or more documents not found.")
        
        for doc in docs:
            # Basic validation, CanAccessDocument handles exact logic, 
            # but we'll check owner/org here as well.
            if doc.owner != user and not user.is_staff:
                if not doc.organization or not doc.organization.members.filter(user=user).exists():
                    raise serializers.ValidationError(f"You don't have access to document {doc.id}")
        return value

class ComparisonResultSerializer(serializers.ModelSerializer):
    documents = DocumentListSerializer(many=True, read_only=True)

    class Meta:
        model = DocumentComparison
        fields = ['id', 'match_score', 'comparison_data', 'conflicts', 'status', 'created_at', 'documents']

class ShareLinkCreateSerializer(serializers.Serializer):
    document_id = serializers.UUIDField()
    expires_in_hours = serializers.IntegerField(default=24, min_value=1, max_value=168)

class ShareLinkSerializer(serializers.ModelSerializer):
    share_url = serializers.SerializerMethodField()

    class Meta:
        model = ShareLink
        fields = ['id', 'token', 'document_id', 'expires_at', 'is_revoked', 'access_count', 'is_expired', 'share_url']

    def get_share_url(self, obj):
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(f"/api/v1/share-links/access/{obj.token}/")
        return f"/api/v1/share-links/access/{obj.token}/"

class SharedDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['id', 'original_filename', 'file_size', 'mime_type', 'created_at']
