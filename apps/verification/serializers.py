
from rest_framework import serializers
from .models import VerificationAction, Application, HITLQueueItem, ValidationResult

class VerificationActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = VerificationAction
        fields = '__all__'

class ApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = '__all__'

class HITLQueueItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = HITLQueueItem
        fields = '__all__'

class ValidationResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ValidationResult
        fields = '__all__'
