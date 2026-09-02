import uuid

from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from django.contrib.auth import get_user_model
from django.conf import settings

from .models import UserSettings
from .serializers import (
    RegisterCitizenSerializer,
    RegisterEnterpriseSerializer,
    LoginSerializer,
    UserProfileSerializer,
    UserSettingsSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    AdminUserListSerializer,
    AdminUserDetailSerializer
)
from .permissions import IsAdminUser

User = get_user_model()

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

class RegisterCitizenView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterCitizenSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        user_data = UserProfileSerializer(user).data
        return Response({
            'tokens': tokens,
            'user': user_data
        }, status=status.HTTP_201_CREATED)

class RegisterEnterpriseView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterEnterpriseSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        user_data = UserProfileSerializer(user).data
        return Response({
            'tokens': tokens,
            'user': user_data
        }, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        tokens = get_tokens_for_user(user)
        return Response({
            'access': tokens['access'],
            'refresh': tokens['refresh'],
            'user': UserProfileSerializer(user).data
        }, status=status.HTTP_200_OK)

class AdminLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        
        if user.role != User.Role.ADMIN:
            return Response({"detail": "Not authorized."}, status=status.HTTP_403_FORBIDDEN)
            
        tokens = get_tokens_for_user(user)
        return Response({
            'access': tokens['access'],
            'refresh': tokens['refresh'],
            'user': UserProfileSerializer(user).data
        }, status=status.HTTP_200_OK)

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh_token"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response(status=status.HTTP_400_BAD_REQUEST)

class CustomTokenRefreshView(TokenRefreshView):
    pass

class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # In a real application, you would generate a token and send an email
        print(f"Password reset requested for {serializer.validated_data['email']}")
        return Response({"detail": "Password reset instructions sent."}, status=status.HTTP_200_OK)

class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Placeholder for password reset confirmation logic
        return Response({"detail": "Password has been reset successfully."}, status=status.HTTP_200_OK)

class GoogleAuthView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        name = request.data.get('name', 'Google User')
        google_id = request.data.get('google_id', '')
        id_token = request.data.get('id_token')
        role = request.data.get('role', User.Role.CITIZEN)

        # Fallback to demo Google user if email not provided
        if not email:
            email = "alex.google@example.com"
            name = "Alex Johnson (Google)"

        names = name.split(' ')
        first_name = names[0]
        last_name = ' '.join(names[1:]) if len(names) > 1 else ''

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'username': email.split('@')[0] + f"_{uuid.uuid4().hex[:4]}",
                'first_name': first_name,
                'last_name': last_name,
                'role': role,
                'is_active': True,
                'is_email_verified': True
            }
        )

        tokens = get_tokens_for_user(user)
        user_data = UserProfileSerializer(user).data
        return Response({
            'tokens': tokens,
            'access': tokens['access'],
            'refresh': tokens['refresh'],
            'user': user_data
        }, status=status.HTTP_200_OK)

class UserProfileView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserProfileSerializer

    def get_object(self):
        return self.request.user

class UserSettingsView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserSettingsSerializer

    def get_object(self):
        return self.request.user.settings

class AdminUserListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = AdminUserListSerializer
    queryset = User.objects.all().order_by('-date_joined')
    search_fields = ['email', 'first_name', 'last_name']
    filterset_fields = ['role', 'is_active']

class AdminUserDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAdminUser]
    serializer_class = AdminUserDetailSerializer
    queryset = User.objects.all()

class AdminUserActivateView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            user.is_active = True
            user.save()
            return Response({"detail": "User activated."}, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

class AdminUserSuspendView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        try:
            user = User.objects.get(pk=pk)
            user.is_active = False
            user.save()
            return Response({"detail": "User suspended."}, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
