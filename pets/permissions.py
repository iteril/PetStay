from rest_framework.permissions import BasePermission


class IsAdminOrStaff(BasePermission):
    """DRF-интерфейс открыт только администраторам сайта."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)
