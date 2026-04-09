

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient
from ..models import Task, Comment
from .conftest import UserFactory

User = get_user_model()


class EndToEndTestCase(APITestCase):
    
    def setUp(self):
        self.client = APIClient()
    
    def test_complete_workflow(self):
        
        admin_data = {
            'email': 'admin@test.com',
            'full_name': 'Admin User',
            'password': 'AdminPass123',
            'password_confirm': 'AdminPass123',
            'role': 'Admin',
        }
        admin_response = self.client.post('/api/auth/register/', admin_data)
        self.assertEqual(admin_response.status_code, status.HTTP_201_CREATED)
        admin_id = admin_response.data['user']['id']
        
        user_data = {
            'email': 'user@test.com',
            'full_name': 'Regular User',
            'password': 'UserPass123',
            'password_confirm': 'UserPass123',
            'role': 'User',
        }
        user_response = self.client.post('/api/auth/register/', user_data)
        self.assertEqual(user_response.status_code, status.HTTP_201_CREATED)
        user_id = user_response.data['user']['id']
        
        admin_login = {
            'email': 'admin@test.com',
            'password': 'AdminPass123',
        }
        admin_login_response = self.client.post('/api/auth/login/', admin_login)
        self.assertEqual(admin_login_response.status_code, status.HTTP_200_OK)
        admin_token = admin_login_response.data['access']
        
        user_login = {
            'email': 'user@test.com',
            'password': 'UserPass123',
        }
        user_login_response = self.client.post('/api/auth/login/', user_login)
        self.assertEqual(user_login_response.status_code, status.HTTP_200_OK)
        user_token = user_login_response.data['access']
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_token}')
        task_data = {
            'title': 'Implement Feature',
            'description': 'Implement new feature X',
            'assigned_to': user_id,
        }
        task_response = self.client.post('/api/tasks/', task_data)
        self.assertEqual(task_response.status_code, status.HTTP_201_CREATED)
        task_id = task_response.data['id']
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {user_token}')
        user_tasks_response = self.client.get('/api/tasks/')
        self.assertEqual(user_tasks_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(user_tasks_response.data['results']), 1)
        
        status_update = {'status': 'In-Progress'}
        update_response = self.client.patch(f'/api/tasks/{task_id}/', status_update)
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        
        comment_data = {'text': 'Started working on this'}
        comment_response = self.client.post(f'/api/tasks/{task_id}/comments/', comment_data)
        self.assertEqual(comment_response.status_code, status.HTTP_201_CREATED)
        
        comments_response = self.client.get(f'/api/tasks/{task_id}/comments/')
        self.assertEqual(comments_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(comments_response.data['results']), 1)
        self.assertEqual(comments_response.data['results'][0]['text'], 'Started working on this')
