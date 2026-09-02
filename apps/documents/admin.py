from django.contrib import admin
from .models import (
    DocumentCategory, DocumentType, Document, OCRResult,
    ExtractedField, DocumentComparison, ShareLink
)

@admin.register(DocumentCategory)
class DocumentCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')

@admin.register(DocumentType)
class DocumentTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'is_active', 'created_at')

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('original_filename', 'owner', 'status', 'created_at')
    list_filter = ('status', 'category', 'document_type')
    search_fields = ('original_filename', 'document_number')

@admin.register(OCRResult)
class OCRResultAdmin(admin.ModelAdmin):
    list_display = ('document', 'processing_time_ms', 'retry_count')

@admin.register(ExtractedField)
class ExtractedFieldAdmin(admin.ModelAdmin):
    list_display = ('document', 'field_name', 'source', 'is_reviewed', 'review_status')
    list_filter = ('source', 'is_reviewed', 'review_status')

@admin.register(DocumentComparison)
class DocumentComparisonAdmin(admin.ModelAdmin):
    list_display = ('id', 'initiated_by', 'status', 'match_score', 'created_at')
    list_filter = ('status',)

@admin.register(ShareLink)
class ShareLinkAdmin(admin.ModelAdmin):
    list_display = ('document', 'created_by', 'expires_at', 'is_revoked', 'access_count')
    list_filter = ('is_revoked',)
