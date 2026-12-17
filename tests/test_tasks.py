"""Automated API tests for Task CRUD, ownership permissions, filtering, and pagination."""

from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from tasks.models import Task


class TaskAPITests(APITestCase):
    """Test suite for Task endpoints, ownership isolation, and query features."""

    def setUp(self):
        self.user_one = User.objects.create_user(
            username='user_one',
            email='one@example.com',
            password='PasswordOne123!',
        )
        self.user_two = User.objects.create_user(
            username='user_two',
            email='two@example.com',
            password='PasswordTwo123!',
        )
        self.list_url = reverse('tasks:task-list')

        self.task_one = Task.objects.create(
            title='Write DRF tests',
            description='Cover all CRUD and auth cases.',
            status=Task.Status.PENDING,
            priority=Task.Priority.HIGH,
            due_date='2026-12-15',
            user=self.user_one,
        )
        self.task_two = Task.objects.create(
            title='Other user private task',
            description='Should never be visible to user_one.',
            status=Task.Status.IN_PROGRESS,
            priority=Task.Priority.LOW,
            user=self.user_two,
        )

    def _authenticate(self, username: str, password: str):
        login_res = self.client.post(
            reverse('accounts:login'),
            {'username': username, 'password': password},
            format='json',
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")

    def test_unauthenticated_access_is_rejected(self):
        list_res = self.client.get(self.list_url)
        detail_res = self.client.get(
            reverse('tasks:task-detail', kwargs={'pk': self.task_one.pk})
        )
        create_res = self.client.post(
            self.list_url, {'title': 'Unauthorized Task'}, format='json'
        )

        self.assertEqual(list_res.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(detail_res.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(create_res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_task_and_prevent_user_spoofing(self):
        self._authenticate('user_one', 'PasswordOne123!')
        payload = {
            'title': 'Deploy TaskFlow',
            'description': 'Prepare deployment checklist',
            'status': 'In Progress',
            'priority': 'Medium',
            'due_date': '2026-12-20',
            'user': self.user_two.id,  # Attempt to assign to another user
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user'], 'user_one')

        created_task = Task.objects.get(id=response.data['id'])
        self.assertEqual(created_task.user, self.user_one)

    def test_list_tasks_only_returns_own_tasks(self):
        self._authenticate('user_one', 'PasswordOne123!')
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], self.task_one.id)

    def test_retrieve_update_patch_delete_own_task(self):
        self._authenticate('user_one', 'PasswordOne123!')
        detail_url = reverse('tasks:task-detail', kwargs={'pk': self.task_one.pk})

        # Retrieve
        get_res = self.client.get(detail_url)
        self.assertEqual(get_res.status_code, status.HTTP_200_OK)
        self.assertEqual(get_res.data['title'], 'Write DRF tests')

        # PUT
        put_res = self.client.put(
            detail_url,
            {
                'title': 'Updated Task Title',
                'description': 'Full replacement update',
                'status': 'In Progress',
                'priority': 'Low',
                'due_date': '2026-12-25',
            },
            format='json',
        )
        self.assertEqual(put_res.status_code, status.HTTP_200_OK)
        self.assertEqual(put_res.data['title'], 'Updated Task Title')
        self.assertEqual(put_res.data['status'], 'In Progress')

        # PATCH
        patch_res = self.client.patch(
            detail_url,
            {'status': 'Completed'},
            format='json',
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data['status'], 'Completed')

        # DELETE
        del_res = self.client.delete(detail_url)
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.filter(pk=self.task_one.pk).exists())

    def test_cannot_access_or_modify_another_users_task(self):
        self._authenticate('user_one', 'PasswordOne123!')
        other_url = reverse('tasks:task-detail', kwargs={'pk': self.task_two.pk})

        self.assertEqual(self.client.get(other_url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            self.client.put(
                other_url,
                {'title': 'Hacked', 'status': 'Completed', 'priority': 'High'},
                format='json',
            ).status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(
            self.client.patch(other_url, {'status': 'Completed'}, format='json').status_code,
            status.HTTP_404_NOT_FOUND,
        )
        self.assertEqual(self.client.delete(other_url).status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Task.objects.filter(pk=self.task_two.pk).exists())

    def test_invalid_task_input_validation(self):
        self._authenticate('user_one', 'PasswordOne123!')
        invalid_payload = {
            'title': '   ',
            'status': 'InvalidStatus',
            'priority': 'Urgent',
            'due_date': 'not-a-date',
        }
        response = self.client.post(self.list_url, invalid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        self.assertIn('title', response.data['details'])
        self.assertIn('status', response.data['details'])
        self.assertIn('priority', response.data['details'])
        self.assertIn('due_date', response.data['details'])

    def test_filtering_searching_ordering_and_pagination(self):
        self._authenticate('user_one', 'PasswordOne123!')
        for idx in range(11):
            Task.objects.create(
                title=f'Alpha Task {idx}',
                status=Task.Status.COMPLETED if idx % 2 == 0 else Task.Status.PENDING,
                priority=Task.Priority.LOW if idx % 2 == 0 else Task.Priority.MEDIUM,
                user=self.user_one,
            )

        # Pagination: default page size is 10, total tasks for user_one = 12
        page_1 = self.client.get(self.list_url)
        self.assertEqual(page_1.status_code, status.HTTP_200_OK)
        self.assertEqual(page_1.data['count'], 12)
        self.assertEqual(len(page_1.data['results']), 10)
        self.assertIsNotNone(page_1.data['next'])

        # Filter by status
        completed_res = self.client.get(self.list_url, {'status': 'Completed'})
        self.assertEqual(completed_res.status_code, status.HTTP_200_OK)
        self.assertTrue(
            all(item['status'] == 'Completed' for item in completed_res.data['results'])
        )

        # Filter by priority
        high_res = self.client.get(self.list_url, {'priority': 'High'})
        self.assertEqual(high_res.status_code, status.HTTP_200_OK)
        self.assertEqual(high_res.data['count'], 1)
        self.assertEqual(high_res.data['results'][0]['title'], 'Write DRF tests')

        # Search by title
        search_res = self.client.get(self.list_url, {'search': 'Alpha Task 10'})
        self.assertEqual(search_res.status_code, status.HTTP_200_OK)
        self.assertEqual(search_res.data['count'], 1)

        # Ordering by created_at ascending
        asc_res = self.client.get(self.list_url, {'ordering': 'created_at'})
        self.assertEqual(asc_res.status_code, status.HTTP_200_OK)
        self.assertEqual(asc_res.data['results'][0]['id'], self.task_one.id)
