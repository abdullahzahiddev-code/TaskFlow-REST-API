"""Custom object-level permissions for Task resources."""

from rest_framework.permissions import BasePermission


class IsTaskOwner(BasePermission):
    """Allow access only to the user who owns the task."""

    message = 'You do not have permission to access or modify this task.'

    def has_object_permission(self, request, view, obj) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and obj.user_id == request.user.id
        )
