"""API views for Task CRUD operations, filtering, searching, and ordering."""

from drf_spectacular.utils import OpenApiExample, OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .filters import TaskFilter
from .models import Task
from .permissions import IsTaskOwner
from .serializers import TaskSerializer


@extend_schema_view(
    list=extend_schema(
        tags=['Tasks'],
        summary='List user tasks',
        description=(
            'Returns a paginated list of tasks owned by the authenticated user. '
            'Supports filtering by `status` and `priority`, searching by `title`, '
            'and ordering by `created_at`.'
        ),
        parameters=[
            OpenApiParameter(
                name='status',
                description='Filter by task status (`Pending`, `In Progress`, `Completed`).',
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name='priority',
                description='Filter by task priority (`Low`, `Medium`, `High`).',
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name='search',
                description='Search tasks by title (case-insensitive substring match).',
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name='ordering',
                description='Order results (e.g., `created_at` or `-created_at`).',
                required=False,
                type=str,
            ),
        ],
    ),
    create=extend_schema(
        tags=['Tasks'],
        summary='Create a new task',
        description='Creates a new task automatically assigned to the authenticated user.',
        examples=[
            OpenApiExample(
                'Create Task',
                value={
                    'title': 'Finish DRF Internship Assignment',
                    'description': 'Implement JWT auth, task CRUD, tests, and Swagger docs.',
                    'status': 'In Progress',
                    'priority': 'High',
                    'due_date': '2026-12-15',
                },
                request_only=True,
            )
        ],
    ),
    retrieve=extend_schema(
        tags=['Tasks'],
        summary='Retrieve a task',
        description='Retrieves a single task owned by the authenticated user.',
    ),
    update=extend_schema(
        tags=['Tasks'],
        summary='Update a task',
        description='Replaces all fields of a task owned by the authenticated user.',
    ),
    partial_update=extend_schema(
        tags=['Tasks'],
        summary='Partially update a task',
        description='Updates one or more fields of a task owned by the authenticated user.',
    ),
    destroy=extend_schema(
        tags=['Tasks'],
        summary='Delete a task',
        description='Deletes a task owned by the authenticated user.',
    ),
)
class TaskViewSet(viewsets.ModelViewSet):
    """CRUD ViewSet for user-owned tasks."""

    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, IsTaskOwner]
    filterset_class = TaskFilter
    search_fields = ['title']
    ordering_fields = ['created_at', 'updated_at', 'due_date', 'priority', 'status']
    ordering = ['-created_at']

    def get_queryset(self):
        """Scope all task queries strictly to the authenticated user."""
        if getattr(self, 'swagger_fake_view', False):
            return Task.objects.none()
        return Task.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """Bind the newly created task to the authenticated user."""
        serializer.save(user=self.request.user)
