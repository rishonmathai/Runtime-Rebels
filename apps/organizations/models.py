from django.db import models
from apps.common.models import BaseModel

class Organization(BaseModel):
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        PENDING = 'pending', 'Pending'
        SUSPENDED = 'suspended', 'Suspended'
    
    name = models.CharField(max_length=255)
    registration_number = models.CharField(max_length=100, unique=True, blank=True)
    industry = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    required_document_types = models.JSONField(default=list, blank=True)
    settings = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'organizations'
        indexes = [models.Index(fields=['status']), models.Index(fields=['name'])]
        
    def __str__(self):
        return self.name
        
    @property
    def member_count(self):
        return self.memberships.count()
        
    @property
    def document_count(self):
        return self.documents.count() if hasattr(self, 'documents') else 0

class OrganizationMembership(BaseModel):
    class MemberRole(models.TextChoices):
        ADMIN = 'Admin', 'Admin'
        VERIFIER = 'Verifier', 'Verifier'
        VIEWER = 'Viewer', 'Viewer'
        
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='memberships')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='org_memberships')
    role = models.CharField(max_length=20, choices=MemberRole.choices, default=MemberRole.VIEWER)
    invited_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='invitations_sent')
    
    class Meta:
        db_table = 'organization_memberships'
        unique_together = ('organization', 'user')
        
    def __str__(self):
        return f"{self.user.email} - {self.role} at {self.organization.name}"
