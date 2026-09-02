import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        CITIZEN = 'citizen', 'Citizen'
        ENTERPRISE = 'enterprise', 'Enterprise'
        ADMIN = 'admin', 'Admin'
    class UseCase(models.TextChoices):
        STUDENT = 'student', 'Student'
        EMPLOYEE = 'employee', 'Employee'
        JOB_SEEKER = 'job_seeker', 'Job Seeker'
        GENERAL = 'general', 'General Public'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CITIZEN)
    use_case = models.CharField(max_length=20, choices=UseCase.choices, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(blank=True)
    avatar = models.URLField(blank=True)
    is_email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'users'
        indexes = [models.Index(fields=['email']), models.Index(fields=['role'])]

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.email


class UserSettings(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    theme = models.CharField(max_length=10, default='light')
    language = models.CharField(max_length=20, default='English')
    notifications = models.JSONField(default=dict, blank=True)
    security = models.JSONField(default=dict, blank=True)
    ai_settings = models.JSONField(default=dict, blank=True)
    document_prefs = models.JSONField(default=dict, blank=True)
    sharing = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_settings'

    def __str__(self):
        return f"Settings for {self.user.email}"
