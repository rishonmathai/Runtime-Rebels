from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, UserSettings

class RegisterCitizenSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ['first_name', 'email', 'phone', 'password', 'use_case']

    def create(self, validated_data):
        password = validated_data.pop('password')
        email = validated_data['email']
        username = email.split('@')[0]
        user = User(
            username=username,
            role=User.Role.CITIZEN,
            **validated_data
        )
        user.set_password(password)
        user.save()
        return user

class RegisterEnterpriseSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(required=True)
    organization_name = serializers.CharField(write_only=True, required=True)
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['first_name', 'email', 'organization_name', 'password']

    def create(self, validated_data):
        password = validated_data.pop('password')
        org_name = validated_data.pop('organization_name')
        email = validated_data['email']
        username = email.split('@')[0]
        
        user = User(
            username=username,
            role=User.Role.ENTERPRISE,
            **validated_data
        )
        user.set_password(password)
        user.save()

        # Assuming organizations app exists with Organization and OrganizationMembership
        try:
            from apps.organizations.models import Organization, OrganizationMembership
            org = Organization.objects.create(name=org_name)
            OrganizationMembership.objects.create(user=user, organization=org, role='admin')
        except ImportError:
            pass
            
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')
        
        if email and password:
            user = authenticate(request=self.context.get('request'), email=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid email or password.')
        else:
            raise serializers.ValidationError('Must include "email" and "password".')
            
        data['user'] = user
        return data

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'phone', 'date_of_birth', 'address', 'avatar', 'role', 'use_case', 'created_at']
        read_only_fields = ['id', 'email', 'role', 'created_at']

class UserSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSettings
        fields = '__all__'
        read_only_fields = ['user']

class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError('No user is associated with this email address.')
        return value

class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8)

class AdminUserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'role', 'phone', 'is_active', 'date_joined', 'last_login', 'use_case']

class AdminUserDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'
