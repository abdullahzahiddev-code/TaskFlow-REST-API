"""Serializers and validation logic for Task resources."""

from rest_framework import serializers

from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    """Serializer for creating, viewing, and updating user tasks.

    The `user` field is strictly read-only so clients cannot assign tasks
    to other users by manipulating the request payload.
    """

    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Task
        fields = (
            'id',
            'title',
            'description',
            'status',
            'priority',
            'due_date',
            'created_at',
            'updated_at',
            'user',
        )
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')

    def validate_title(self, value: str) -> str:
        """Ensure task title is non-empty after stripping whitespace."""
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError('Task title cannot be empty or whitespace.')
        return cleaned
