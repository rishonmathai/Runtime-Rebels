from rest_framework import permissions

class CanAccessDocument(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff or request.user.is_superuser:
            return True
        
        if obj.owner == request.user:
            return True
            
        if obj.organization and obj.organization.members.filter(user=request.user).exists():
            return True
            
        return False
