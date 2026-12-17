"""Root URL configuration for TaskFlow RESTful API."""

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework.permissions import AllowAny


def api_root(request):
    """Return a clean JSON overview of available TaskFlow API endpoints."""
    return JsonResponse(
        {
            'name': 'TaskFlow RESTful API',
            'version': '1.0.0',
            'status': 'running',
            'documentation': {
                'swagger_ui': request.build_absolute_uri('/api/docs/'),
                'redoc': request.build_absolute_uri('/api/redoc/'),
                'openapi_schema': request.build_absolute_uri('/api/schema/'),
            },
            'endpoints': {
                'auth': request.build_absolute_uri('/api/auth/'),
                'tasks': request.build_absolute_uri('/api/tasks/'),
                'admin': request.build_absolute_uri('/admin/'),
            },
        }
    )


urlpatterns = [
    path('', api_root, name='api-root'),
    path('admin/', admin.site.urls),
    # API endpoints
    path('api/auth/', include('accounts.urls')),
    path('api/tasks/', include('tasks.urls')),
    # OpenAPI / Swagger / ReDoc documentation
    path(
        'api/schema/',
        SpectacularAPIView.as_view(permission_classes=[AllowAny]),
        name='schema',
    ),
    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(url_name='schema', permission_classes=[AllowAny]),
        name='swagger-ui',
    ),
    path(
        'api/redoc/',
        SpectacularRedocView.as_view(url_name='schema', permission_classes=[AllowAny]),
        name='redoc',
    ),
]
