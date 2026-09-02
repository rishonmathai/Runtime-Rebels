import uuid
from django.db import models
from django.utils import timezone
from apps.common.models import BaseModel, SoftDeleteModel

class DocumentCategory(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'document_categories'

    def __str__(self):
        return self.name

class DocumentType(BaseModel):
    category = models.ForeignKey(DocumentCategory, on_delete=models.CASCADE, related_name='document_types')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'document_types'
        unique_together = ('category', 'name')

    def __str__(self):
        return f"{self.category.name} - {self.name}"

class Document(SoftDeleteModel):
    STATUS_CHOICES = [
        ('UPLOADED', 'Uploaded'),
        ('PROCESSING', 'Processing'),
        ('REVIEW_NEEDED', 'Review Needed'),
        ('VERIFIED', 'Verified'),
        ('REJECTED', 'Rejected'),
        ('FAILED', 'Failed'),
        ('ARCHIVED', 'Archived'),
    ]

    owner = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='documents')
    organization = models.ForeignKey('organizations.Organization', on_delete=models.SET_NULL, null=True, blank=True, related_name='documents')
    category = models.ForeignKey(DocumentCategory, on_delete=models.SET_NULL, null=True, blank=True)
    document_type = models.ForeignKey(DocumentType, on_delete=models.SET_NULL, null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='UPLOADED')
    original_filename = models.CharField(max_length=255)
    stored_file_key = models.CharField(max_length=500)
    mime_type = models.CharField(max_length=100)
    file_size = models.PositiveIntegerField()
    file_hash = models.CharField(max_length=64, blank=True)
    document_number = models.CharField(max_length=100, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    issuing_authority = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)
    assigned_to = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_documents')
    metadata = models.JSONField(default=dict)

    class Meta:
        db_table = 'documents'
        indexes = [
            models.Index(fields=['owner', 'status']),
            models.Index(fields=['organization', 'status']),
            models.Index(fields=['status']),
            models.Index(fields=['file_hash']),
        ]

    def __str__(self):
        return self.original_filename

class OCRResult(BaseModel):
    document = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='ocr_result')
    raw_text = models.TextField(blank=True)
    structured_data = models.JSONField(default=dict)
    processing_time_ms = models.PositiveIntegerField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    retry_count = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = 'ocr_results'

    def __str__(self):
        return f"OCR for {self.document.original_filename}"

class ExtractedField(BaseModel):
    SOURCE_CHOICES = [
        ('OCR', 'OCR'),
        ('MANUAL', 'Manual'),
    ]
    REVIEW_STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('EDITED', 'Edited'),
    ]

    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='extracted_fields')
    field_name = models.CharField(max_length=100)
    field_value = models.TextField(blank=True)
    confidence_score = models.FloatField(null=True, blank=True)
    source = models.CharField(max_length=10, choices=SOURCE_CHOICES, default='OCR')
    is_reviewed = models.BooleanField(default=False)
    original_value = models.TextField(blank=True)
    review_status = models.CharField(max_length=20, choices=REVIEW_STATUS_CHOICES, default='PENDING')

    class Meta:
        db_table = 'extracted_fields'

    def __str__(self):
        return f"{self.field_name}: {self.field_value}"

class DocumentComparison(BaseModel):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    documents = models.ManyToManyField(Document)
    initiated_by = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    match_score = models.FloatField(null=True, blank=True)
    comparison_data = models.JSONField(default=dict)
    conflicts = models.JSONField(default=list)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')

    class Meta:
        db_table = 'document_comparisons'

    def __str__(self):
        return f"Comparison {self.id} - Status: {self.status}"

class ShareLink(BaseModel):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='share_links')
    token = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    expires_at = models.DateTimeField()
    is_revoked = models.BooleanField(default=False)
    access_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'share_links'

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    @property
    def is_valid(self):
        return not self.is_revoked and not self.is_expired

    def __str__(self):
        return f"Share link for {self.document.original_filename}"
