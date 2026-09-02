
from django.db import models
from apps.common.models import BaseModel

class VerificationAction(BaseModel):
    document = models.ForeignKey('documents.Document', on_delete=models.CASCADE)
    actor = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    previous_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    comment = models.TextField(blank=True)
    
    class Meta:
        db_table = 'verification_actions'
        ordering = ['-created_at']

class Application(BaseModel):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('REVIEW', 'Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    )
    document = models.ForeignKey('documents.Document', on_delete=models.CASCADE)
    applicant = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='applications')
    application_type = models.CharField(max_length=50, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    assigned_to = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='assigned_applications')
    review_notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'applications'

class HITLQueueItem(BaseModel):
    PRIORITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    )
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('IN_REVIEW', 'In Review'),
        ('RESOLVED', 'Resolved'),
    )
    document = models.ForeignKey('documents.Document', on_delete=models.CASCADE)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='LOW')
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    assigned_to = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='assigned_hitl_items')
    resolution_notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'hitl_queue'

class ValidationResult(BaseModel):
    STATUS_CHOICES = (
        ('PASSED', 'Passed'),
        ('REVIEW', 'Review'),
        ('FAILED', 'Failed'),
    )
    document = models.OneToOneField('documents.Document', on_delete=models.CASCADE)
    rules_passed = models.JSONField(default=list)
    rules_failed = models.JSONField(default=list)
    overall_status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    confidence_score = models.FloatField(null=True)
    details = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'validation_results'
