
from django.db import models
from apps.common.models import BaseModel

class SystemSettings(BaseModel):
    key = models.CharField(max_length=100, unique=True)
    value = models.JSONField(default=dict)
    description = models.CharField(max_length=255, blank=True)
    
    class Meta:
        db_table = 'system_settings'
