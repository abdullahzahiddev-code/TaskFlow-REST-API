"""Authentication and user profile views for TaskFlow."""

from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .serializers import (
    LogoutSerializer,
    UserProfileSerializer,
    UserRegistrationSerializer,
)


@extend_schema(
    tags=['Authentication'],
    summary='Register a new user',
    description='Creates a new user account with a securely hashed password.',
    request=UserRegistrationSerializer,
    responses={
        201: OpenApiResponse(
            response=UserRegistrationSerializer,
            description='User registered successfully.',
        ),
        400: OpenApiResponse(description='Validation error.'),
    },
    examples=[
        OpenApiExample(
            'Register User',
            value={
                'username': 'alex_dev',
                'email': 'alex@example.com',
                'password': 'StrongPassword123!',
            },
            request_only=True,
        )
    ],
)
class RegisterView(generics.CreateAPIView):
    """Register a new user account."""

    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]


@extend_schema(
    tags=['Authentication'],
    summary='Log in and obtain JWT tokens',
    description='Authenticates a user with username and password and returns access and refresh JWT tokens.',
    examples=[
        OpenApiExample(
            'Login Credentials',
            value={
                'username': 'alex_dev',
                'password': 'StrongPassword123!',
            },
            request_only=True,
        )
    ],
)
class CustomTokenObtainPairView(TokenObtainPairView):
    """Obtain JWT access and refresh token pair."""

    permission_classes = [AllowAny]


@extend_schema(
    tags=['Authentication'],
    summary='Refresh JWT access token',
    description='Exchanges a valid refresh token for a new access token (and rotated refresh token).',
)
class CustomTokenRefreshView(TokenRefreshView):
    """Refresh an expired JWT access token using a valid refresh token."""

    permission_classes = [AllowAny]


@extend_schema(
    tags=['Authentication'],
    summary='Log out and blacklist refresh token',
    description='Blacklists the provided JWT refresh token so it can no longer be used.',
    request=LogoutSerializer,
    responses={
        200: OpenApiResponse(description='Successfully logged out.'),
        400: OpenApiResponse(description='Invalid or already blacklisted refresh token.'),
        401: OpenApiResponse(description='Authentication credentials were not provided or are invalid.'),
    },
    examples=[
        OpenApiExample(
            'Logout Request',
            value={'refresh': '<your_refresh_token>'},
            request_only=True,
        )
    ],
)
class LogoutView(APIView):
    """Blacklist the user's refresh token to log out."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(
            {'detail': 'Successfully logged out.'},
            status=status.HTTP_200_OK,
        )


@extend_schema(
    tags=['Authentication'],
    summary='Get authenticated user profile',
    description='Returns the profile details of the currently authenticated user.',
    responses={
        200: UserProfileSerializer,
        401: OpenApiResponse(description='Authentication credentials were not provided or are invalid.'),
    },
)
class ProfileView(generics.RetrieveAPIView):
    """Retrieve the authenticated user's profile."""

    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
