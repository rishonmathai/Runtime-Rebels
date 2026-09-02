
from django.db import models
from apps.common.models import BaseModel

class AuditLog(BaseModel):
    MODULE_CHOICES = (
        ('USERS', 'Users'), ('ENTERPRISES', 'Enterprises'), ('DOCUMENTS', 'Documents'),
        ('PROCESSING', 'Processing'), ('VALIDATION', 'Validation'), ('EXTRACTION', 'Extraction'),
        ('SETTINGS', 'Settings'), ('AUTHENTICATION', 'Authentication'), ('NOTIFICATIONS', 'Notifications'),
        ('SYSTEM', 'System'),
    )
    STATUS_CHOICES = (
        ('SUCCESS', 'Success'), ('WARNING', 'Warning'), ('FAILED', 'Failed'),
    )
    actor = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    event_name = models.CharField(max_length=255)
    module = models.CharField(max_length=50, choices=MODULE_CHOICES)
    target_resource = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    ip_address = models.GenericIPAddressField(null=True)
    metadata = models.JSONField(default=dict)
    
    class Meta:
        db_table = 'audit_logs'
        ordering = ['-created_at']
