"""FilterSet definitions for querying Task resources."""

import django_filters

from .models import Task


class TaskFilter(django_filters.FilterSet):
    """Filter tasks by status and priority."""

    status = django_filters.ChoiceFilter(choices=Task.Status.choices)
    priority = django_filters.ChoiceFilter(choices=Task.Priority.choices)

    class Meta:
        model = Task
        fields = ['status', 'priority']
