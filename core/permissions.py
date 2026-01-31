"""Custom DRF permissions for Clean Architecture."""

from rest_framework.permissions import BasePermission


class IsOwnerOrAdmin(BasePermission):
    """Only allow owners or admins to access the object."""

    message = "You do not have permission to access this resource."

    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True
        if hasattr(obj, "user"):
            return obj.user == request.user
        if hasattr(obj, "owner"):
            return obj.owner == request.user
        return False


class IsAdminOrReadOnly(BasePermission):
    """Allow read-only for everyone, write only for admins."""

    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return request.user and request.user.is_staff


class HasRole(BasePermission):
    """
    RBAC permission check.

    Usage:
        class MyView(APIView):
            permission_classes = [HasRole]
            required_roles = ['admin', 'manager']
    """

    def has_permission(self, request, view):
        required_roles = getattr(view, "required_roles", [])
        if not required_roles:
            return True
        if not request.user.is_authenticated:
            return False
        if request.user.is_staff:
            return True
        user_role = getattr(request.user, "role", None)
        return user_role in required_roles
