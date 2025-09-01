from rest_framework.permissions import BasePermission
from .accounts.models import RolePermission, Resource


class CustomAccessPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        resource_name = getattr(view, 'resource_name', None)
        required_permission = getattr(view, 'required_permission', None)
        if not resource_name or not required_permission:
            return False

        roles = user.user_role.values_list('role', flat=True)
        resource = Resource.objects.filter(name=resource_name).first()
        if not resource:
            return False

        perms = RolePermission.objects.filter(
            role_id__in=roles,
            resource=resource,
            permission__name=required_permission,
            can_perform=True,
        )
        return perms.exists()