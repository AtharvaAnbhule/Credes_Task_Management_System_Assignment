

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from .conftest import UserFactory

User = get_user_model()


class UserRegistrationTestCase(APITestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.register_url = '/api/auth/register/'
    
    def test_user_registration_success(self):
        data = {
            'email': 'newuser@test.com',
            'full_name': 'New User',
            'password': 'TestPass123',
            'password_confirm': 'TestPass123',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('user', response.data)
        self.assertEqual(response.data['user']['email'], 'newuser@test.com')
    
    def test_user_registration_password_mismatch(self):
        data = {
            'email': 'newuser@test.com',
            'full_name': 'New User',
            'password': 'TestPass123',
            'password_confirm': 'DifferentPass123',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_user_registration_short_password(self):
        data = {
            'email': 'newuser@test.com',
            'full_name': 'New User',
            'password': 'Short1',
            'password_confirm': 'Short1',
        }
        response = self.client.post(self.register_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class UserLoginTestCase(APITestCase):
    
    def setUp(self):
        self.client = APIClient()
        self.login_url = '/api/auth/login/'
        self.user = UserFactory.create_user(email='testuser@test.com')
    
    def test_login_success(self):
        data = {
            'email': 'testuser@test.com',
            'password': 'testpass123',
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    
    def test_login_invalid_credentials(self):
        data = {
            'email': 'testuser@test.com',
            'password': 'wrongpassword',
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_login_inactive_user(self):
        self.user.is_active = False
        self.user.save()
        
        data = {
            'email': 'testuser@test.com',
            'password': 'testpass123',
        }
        response = self.client.post(self.login_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
