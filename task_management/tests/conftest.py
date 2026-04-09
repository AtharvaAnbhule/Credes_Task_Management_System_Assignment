

from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class UserFactory:
    
    @staticmethod
    def create_admin(**kwargs):
        data = {
            'email': 'admin@test.com',
            'full_name': 'Admin User',
            'password': 'testpass123',
            'role': 'Admin',
        }
        data.update(kwargs)
        return User.objects.create_user(**data)
    
    @staticmethod
    def create_user(**kwargs):
        data = {
            'email': 'user@test.com',
            'full_name': 'Regular User',
            'password': 'testpass123',
            'role': 'User',
        }
        data.update(kwargs)
        return User.objects.create_user(**data)
