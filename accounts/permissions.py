from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Allow access only to Admin users."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == 'admin':
            return True
        return False


class IsAuditorOrAdmin(BasePermission):
    """Allow access to Auditor and Admin users."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == 'auditor' or request.user.role == 'admin':
            return True
        return False


class IsTechnicianOrAdmin(BasePermission):
    """Allow access to Technician and Admin users."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == 'technician' or request.user.role == 'admin':
            return True
        return False
