

from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from ..models import Task, Comment
from .conftest import UserFactory

User = get_user_model()


class CommentCreationTestCase(APITestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.admin = UserFactory.create_admin(email='admin@test.com')
        self.user = UserFactory.create_user(email='user@test.com')
        self.task = Task.objects.create(
            title='Test Task',
            description='Description',
            assigned_to=self.user,
        )
        self.url = f'/api/tasks/{self.task.id}/comments/'
    
    def test_user_can_comment_on_assigned_task(self):
        self.client.force_authenticate(user=self.user)
        data = {'text': 'Test comment'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['text'], 'Test comment')
    
    def test_user_cannot_comment_on_others_task(self):
        other_user = UserFactory.create_user(email='other@test.com')
        self.client.force_authenticate(user=other_user)
        data = {'text': 'Test comment'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_admin_can_comment_on_any_task(self):
        self.client.force_authenticate(user=self.admin)
        data = {'text': 'Admin comment'}
        response = self.client.post(self.url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class CommentListTestCase(APITestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.admin = UserFactory.create_admin(email='admin@test.com')
        self.user = UserFactory.create_user(email='user@test.com')
        self.task = Task.objects.create(
            title='Test Task',
            description='Description',
            assigned_to=self.user,
        )
        
        Comment.objects.create(
            task=self.task,
            author=self.user,
            text='User comment',
        )
        Comment.objects.create(
            task=self.task,
            author=self.admin,
            text='Admin comment',
        )
        
        self.url = f'/api/tasks/{self.task.id}/comments/'
    
    def test_user_sees_comments_on_assigned_task(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
    
    def test_admin_sees_all_comments(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
