from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from apps.common.permissions import IsAdmin
from .models import Organization, OrganizationMembership
from .permissions import IsOrganizationMember, IsOrganizationAdmin
from .serializers import (
    OrganizationSerializer,
    OrganizationMemberSerializer,
    InviteMemberSerializer,
    UpdateMemberRoleSerializer,
    RequiredDocumentChecklistSerializer,
    AdminEnterpriseListSerializer,
    AdminEnterpriseCreateSerializer
)

User = get_user_model()

# User-facing views

class OrganizationDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = OrganizationSerializer
    permission_classes = [IsAuthenticated, IsOrganizationMember]

    def get_object(self):
        membership = get_object_or_404(OrganizationMembership, user=self.request.user)
        return membership.organization

class OrganizationMemberListView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsOrganizationMember]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return InviteMemberSerializer
        return OrganizationMemberSerializer

    def get_queryset(self):
        membership = get_object_or_404(OrganizationMembership, user=self.request.user)
        return OrganizationMembership.objects.filter(organization=membership.organization)
        
    def create(self, request, *args, **kwargs):
        # Only admin can invite
        if not OrganizationMembership.objects.filter(user=request.user, role=OrganizationMembership.MemberRole.ADMIN).exists():
            return Response({"detail": "Only admins can invite members."}, status=status.HTTP_403_FORBIDDEN)
            
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        role = serializer.validated_data['role']
        
        user_to_invite = User.objects.get(email=email)
        org = OrganizationMembership.objects.get(user=request.user).organization
        
        membership = OrganizationMembership.objects.create(
            organization=org,
            user=user_to_invite,
            role=role,
            invited_by=request.user
        )
        
        response_serializer = OrganizationMemberSerializer(membership)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

class OrganizationMemberDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UpdateMemberRoleSerializer
    permission_classes = [IsAuthenticated, IsOrganizationAdmin]
    queryset = OrganizationMembership.objects.all()

    def get_queryset(self):
        org = get_object_or_404(OrganizationMembership, user=self.request.user).organization
        return OrganizationMembership.objects.filter(organization=org)

class RequiredDocumentChecklistView(APIView):
    permission_classes = [IsAuthenticated, IsOrganizationMember]

    def get(self, request):
        org = get_object_or_404(OrganizationMembership, user=request.user).organization
        serializer = RequiredDocumentChecklistSerializer(org)
        return Response(serializer.data)

    def put(self, request):
        if not OrganizationMembership.objects.filter(user=request.user, role=OrganizationMembership.MemberRole.ADMIN).exists():
            return Response({"detail": "Only admins can modify required documents."}, status=status.HTTP_403_FORBIDDEN)
            
        org = get_object_or_404(OrganizationMembership, user=request.user).organization
        serializer = RequiredDocumentChecklistSerializer(org, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

# Admin views

class AdminEnterpriseListView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    queryset = Organization.objects.all()

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AdminEnterpriseCreateSerializer
        return AdminEnterpriseListSerializer

class AdminEnterpriseDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer

class AdminEnterpriseActivateView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request, pk):
        org = get_object_or_404(Organization, pk=pk)
        org.status = Organization.Status.ACTIVE
        org.save()
        return Response({"status": "active"}, status=status.HTTP_200_OK)

class AdminEnterpriseSuspendView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request, pk):
        org = get_object_or_404(Organization, pk=pk)
        org.status = Organization.Status.SUSPENDED
        org.save()
        return Response({"status": "suspended"}, status=status.HTTP_200_OK)
