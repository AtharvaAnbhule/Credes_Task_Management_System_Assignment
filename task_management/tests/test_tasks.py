

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from ..models import Task
from .conftest import UserFactory

User = get_user_model()


class TaskCreationTestCase(APITestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.admin = UserFactory.create_admin(email='admin@test.com')
        self.user = UserFactory.create_user(email='user@test.com')
        self.url = '/api/tasks/'
    
    def test_admin_can_create_task(self):
        self.client.force_authenticate(user=self.admin)
        data = {
            'title': 'Test Task',
            'description': 'Test Description',
            'assigned_to': self.user.id,
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Test Task')
    
    def test_regular_user_cannot_create_task(self):
        self.client.force_authenticate(user=self.user)
        data = {
            'title': 'Test Task',
            'description': 'Test Description',
            'assigned_to': self.user.id,
        }
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class TaskListTestCase(APITestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.admin = UserFactory.create_admin(email='admin@test.com')
        self.user1 = UserFactory.create_user(email='user1@test.com')
        self.user2 = UserFactory.create_user(email='user2@test.com')
        self.url = '/api/tasks/'
        
        self.task1 = Task.objects.create(
            title='Task 1',
            description='Description 1',
            assigned_to=self.user1,
        )
        self.task2 = Task.objects.create(
            title='Task 2',
            description='Description 2',
            assigned_to=self.user2,
        )
    
    def test_admin_sees_all_tasks(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
    
    def test_user_sees_only_assigned_tasks(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Task 1')


class TaskStatusUpdateTestCase(APITestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.user = UserFactory.create_user(email='user@test.com')
        self.task = Task.objects.create(
            title='Test Task',
            description='Description',
            status=Task.StatusChoices.TODO,
            assigned_to=self.user,
        )
        self.url = f'/api/tasks/{self.task.id}/status/'
    
    def test_valid_status_transition(self):
        self.client.force_authenticate(user=self.user)
        data = {'status': Task.StatusChoices.IN_PROGRESS}
        response = self.client.patch(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.StatusChoices.IN_PROGRESS)
    
    def test_invalid_status_transition(self):
        self.client.force_authenticate(user=self.user)
        self.task.status = Task.StatusChoices.DONE
        self.task.save()
        
        data = {'status': Task.StatusChoices.TODO}
        response = self.client.patch(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
