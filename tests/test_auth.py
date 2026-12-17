"""Automated API tests for authentication, JWT handling, and documentation endpoints."""

from datetime import timedelta

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken


class AuthenticationAPITests(APITestCase):
    """Test suite for user registration, JWT login, refresh, logout, and profile."""

    def setUp(self):
        self.register_url = reverse('accounts:register')
        self.login_url = reverse('accounts:login')
        self.refresh_url = reverse('accounts:token_refresh')
        self.logout_url = reverse('accounts:logout')
        self.profile_url = reverse('accounts:profile')
        self.user_data = {
            'username': 'alex_dev',
            'email': 'alex@example.com',
            'password': 'StrongPassword123!',
        }

    def test_user_registration_success(self):
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['username'], 'alex_dev')
        self.assertEqual(response.data['email'], 'alex@example.com')
        self.assertNotIn('password', response.data)

        user = User.objects.get(username='alex_dev')
        self.assertTrue(user.check_password('StrongPassword123!'))
        self.assertNotEqual(user.password, 'StrongPassword123!')

    def test_registration_rejects_duplicate_username_and_email(self):
        User.objects.create_user(**self.user_data)

        dup_user = {
            'username': 'alex_dev',
            'email': 'other@example.com',
            'password': 'StrongPassword123!',
        }
        res_user = self.client.post(self.register_url, dup_user, format='json')
        self.assertEqual(res_user.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(res_user.data['success'])

        dup_email = {
            'username': 'new_user',
            'email': 'alex@example.com',
            'password': 'StrongPassword123!',
        }
        res_email = self.client.post(self.register_url, dup_email, format='json')
        self.assertEqual(res_email.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(res_email.data['success'])

    def test_registration_rejects_weak_password_and_mismatch(self):
        weak_payload = {
            'username': 'weak_user',
            'email': 'weak@example.com',
            'password': '123',
        }
        res_weak = self.client.post(self.register_url, weak_payload, format='json')
        self.assertEqual(res_weak.status_code, status.HTTP_400_BAD_REQUEST)

        mismatch_payload = {
            'username': 'mismatch_user',
            'email': 'mismatch@example.com',
            'password': 'StrongPassword123!',
            'password_confirm': 'DifferentPassword123!',
        }
        res_mismatch = self.client.post(self.register_url, mismatch_payload, format='json')
        self.assertEqual(res_mismatch.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_returns_jwt_tokens(self):
        User.objects.create_user(**self.user_data)
        response = self.client.post(
            self.login_url,
            {'username': 'alex_dev', 'password': 'StrongPassword123!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_with_invalid_credentials_fails(self):
        User.objects.create_user(**self.user_data)
        response = self.client.post(
            self.login_url,
            {'username': 'alex_dev', 'password': 'WrongPassword!'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(response.data['success'])

    def test_profile_requires_valid_jwt_authentication(self):
        user = User.objects.create_user(**self.user_data)

        # Unauthenticated
        unauth_res = self.client.get(self.profile_url)
        self.assertEqual(unauth_res.status_code, status.HTTP_401_UNAUTHORIZED)

        # Invalid token
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid.jwt.token')
        invalid_res = self.client.get(self.profile_url)
        self.assertEqual(invalid_res.status_code, status.HTTP_401_UNAUTHORIZED)

        # Expired token
        expired_token = AccessToken.for_user(user)
        expired_token.set_exp(lifetime=timedelta(seconds=-10))
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {expired_token}')
        expired_res = self.client.get(self.profile_url)
        self.assertEqual(expired_res.status_code, status.HTTP_401_UNAUTHORIZED)

        # Valid login token
        login_res = self.client.post(
            self.login_url,
            {'username': 'alex_dev', 'password': 'StrongPassword123!'},
            format='json',
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")
        ok_res = self.client.get(self.profile_url)
        self.assertEqual(ok_res.status_code, status.HTTP_200_OK)
        self.assertEqual(ok_res.data['username'], 'alex_dev')
        self.assertEqual(ok_res.data['email'], 'alex@example.com')

    def test_token_refresh_and_logout_blacklist(self):
        User.objects.create_user(**self.user_data)
        login_res = self.client.post(
            self.login_url,
            {'username': 'alex_dev', 'password': 'StrongPassword123!'},
            format='json',
        )
        access = login_res.data['access']
        refresh = login_res.data['refresh']

        # Refresh works
        refresh_res = self.client.post(
            self.refresh_url, {'refresh': refresh}, format='json'
        )
        self.assertEqual(refresh_res.status_code, status.HTTP_200_OK)
        self.assertIn('access', refresh_res.data)
        new_refresh = refresh_res.data['refresh']

        # Logout blacklists the active refresh token
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        logout_res = self.client.post(
            self.logout_url, {'refresh': new_refresh}, format='json'
        )
        self.assertEqual(logout_res.status_code, status.HTTP_200_OK)

        # Using blacklisted refresh token fails
        reuse_res = self.client.post(
            self.refresh_url, {'refresh': new_refresh}, format='json'
        )
        self.assertEqual(reuse_res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_swagger_and_redoc_endpoints_accessible(self):
        root_res = self.client.get(reverse('api-root'))
        schema_res = self.client.get(reverse('schema'))
        docs_res = self.client.get(reverse('swagger-ui'))
        redoc_res = self.client.get(reverse('redoc'))

        self.assertEqual(root_res.status_code, status.HTTP_200_OK)
        self.assertEqual(root_res.json()['status'], 'running')
        self.assertEqual(schema_res.status_code, status.HTTP_200_OK)
        self.assertEqual(docs_res.status_code, status.HTTP_200_OK)
        self.assertEqual(redoc_res.status_code, status.HTTP_200_OK)
