
from rest_framework import serializers
from .models import AuditLog

class AuditLogListSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = ['id', 'actor', 'event_name', 'module', 'status', 'created_at']

class AuditLogDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = '__all__'
