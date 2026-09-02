
from django.db import models
from apps.common.models import BaseModel

class Notification(BaseModel):
    EVENT_TYPE_CHOICES = (
        ('UPLOAD_SUCCESS', 'Upload Success'),
        ('OCR_STARTED', 'OCR Started'),
        ('OCR_COMPLETED', 'OCR Completed'),
        ('OCR_FAILED', 'OCR Failed'),
        ('REVIEW_NEEDED', 'Review Needed'),
        ('VERIFIED', 'Verified'),
        ('REJECTED', 'Rejected'),
        ('SHARE_CREATED', 'Share Created'),
        ('MEMBER_INVITED', 'Member Invited'),
        ('MEMBER_ROLE_UPDATED', 'Member Role Updated'),
        ('REVERIFICATION_REQUEST', 'Reverification Request'),
        ('SYSTEM', 'System'),
    )
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='notifications')
    event_type = models.CharField(max_length=50, choices=EVENT_TYPE_CHOICES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    related_document = models.ForeignKey('documents.Document', on_delete=models.SET_NULL, null=True, blank=True)
    link = models.CharField(max_length=255, blank=True)
    
    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']

class Reminder(BaseModel):
    PRIORITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    )
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='reminders')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    due_date = models.DateField()
    is_completed = models.BooleanField(default=False)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    document = models.ForeignKey('documents.Document', on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        db_table = 'reminders'
        ordering = ['due_date']
