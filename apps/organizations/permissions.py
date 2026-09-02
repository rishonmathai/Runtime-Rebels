from rest_framework.permissions import BasePermission
from .models import OrganizationMembership

class IsOrganizationMember(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return OrganizationMembership.objects.filter(user=request.user).exists()

class IsOrganizationAdmin(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return OrganizationMembership.objects.filter(
            user=request.user, role=OrganizationMembership.MemberRole.ADMIN
        ).exists()

class IsOrganizationVerifier(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return OrganizationMembership.objects.filter(
            user=request.user,
            role__in=[OrganizationMembership.MemberRole.ADMIN, OrganizationMembership.MemberRole.VERIFIER]
        ).exists()
