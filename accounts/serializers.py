"""Serializers for user registration, profile retrieval, and JWT logout."""

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Validates and creates a new user account with a securely hashed password."""

    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'},
        help_text='Strong password meeting Django password validation rules.',
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=False,
        style={'input_type': 'password'},
        help_text='Optional password confirmation; must match password if provided.',
    )

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'password_confirm')
        read_only_fields = ('id',)

    def validate_username(self, value: str) -> str:
        """Ensure username is unique (case-insensitive) and non-blank."""
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError('Username cannot be blank.')
        if User.objects.filter(username__iexact=cleaned).exists():
            raise serializers.ValidationError('A user with this username already exists.')
        return cleaned

    def validate_email(self, value: str) -> str:
        """Ensure email is normalized and unique."""
        cleaned = value.strip().lower()
        if User.objects.filter(email__iexact=cleaned).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return cleaned

    def validate(self, attrs: dict) -> dict:
        """Validate password strength and optional password confirmation match."""
        password = attrs.get('password')
        password_confirm = attrs.pop('password_confirm', None)

        if password_confirm is not None and password != password_confirm:
            raise serializers.ValidationError(
                {'password_confirm': 'Password confirmation does not match.'}
            )

        validate_password(password)
        return attrs

    def create(self, validated_data: dict) -> User:
        """Create user via create_user so the password is hashed."""
        return User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )


class UserProfileSerializer(serializers.ModelSerializer):
    """Read-only serializer for the authenticated user's profile."""

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'date_joined')
        read_only_fields = fields


class LogoutSerializer(serializers.Serializer):
    """Validates and blacklists a JWT refresh token on logout."""

    refresh = serializers.CharField(
        required=True,
        help_text='The JWT refresh token to blacklist.',
    )

    def validate_refresh(self, value: str) -> str:
        """Verify the refresh token is valid and not already blacklisted."""
        try:
            token = RefreshToken(value)
            token.blacklist()
        except TokenError as exc:
            raise serializers.ValidationError('Invalid or already blacklisted refresh token.') from exc
        return value
