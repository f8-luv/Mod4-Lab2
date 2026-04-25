from rest_framework.permissions import BasePermission

class IsOwner(BasePermission):
    """Allow access only to the owner of the payment record."""
    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user