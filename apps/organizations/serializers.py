import random
import string
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Organization, OrganizationMembership

User = get_user_model()

class OrganizationSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(read_only=True)
    document_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Organization
        fields = [
            'id', 'name', 'registration_number', 'industry', 'email', 
            'phone', 'status', 'required_document_types', 'member_count', 
            'document_count', 'created_at'
        ]
        read_only_fields = ['id', 'registration_number', 'created_at']

    def update(self, instance, validated_data):
        # Prevent non-admins from changing status (handled in view but good here too)
        if 'status' in validated_data and getattr(self.context['request'], 'user', None) and not self.context['request'].user.is_staff:
            validated_data.pop('status')
        return super().update(instance, validated_data)

class OrganizationMemberSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(source='user.id', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = OrganizationMembership
        fields = ['id', 'user_id', 'first_name', 'last_name', 'email', 'role', 'created_at']
        read_only_fields = ['id', 'created_at']

class InviteMemberSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role = serializers.ChoiceField(choices=OrganizationMembership.MemberRole.choices, default=OrganizationMembership.MemberRole.VIEWER)

    def validate_email(self, value):
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("User with this email does not exist.")
        
        request = self.context.get('request')
        if not request:
            return value

        try:
            organization = OrganizationMembership.objects.get(user=request.user).organization
            if OrganizationMembership.objects.filter(organization=organization, user=user).exists():
                raise serializers.ValidationError("User is already a member of this organization.")
        except OrganizationMembership.DoesNotExist:
            pass
            
        return value

class UpdateMemberRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationMembership
        fields = ['role']

class RequiredDocumentChecklistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ['required_document_types']

class AdminEnterpriseListSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(read_only=True)
    document_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Organization
        fields = [
            'id', 'name', 'registration_number', 'industry', 'email', 
            'phone', 'status', 'member_count', 'document_count', 'created_at'
        ]

class AdminEnterpriseCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ['name', 'industry', 'email', 'phone']

    def create(self, validated_data):
        # Generate registration_number ORG-XXXX
        random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        validated_data['registration_number'] = f"ORG-{random_suffix}"
        validated_data['status'] = Organization.Status.PENDING
        return super().create(validated_data)
