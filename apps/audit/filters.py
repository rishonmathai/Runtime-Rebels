
import django_filters
from .models import AuditLog

class AuditLogFilter(django_filters.FilterSet):
    class Meta:
        model = AuditLog
        fields = ['module', 'status', 'event_name', 'actor']
