
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from ..managers import CustomUserManager


class User(AbstractBaseUser, PermissionsMixin):
   

    class RoleChoices(models.TextChoices):
       
        ADMIN = 'Admin', 'Administrator'
        USER = 'User', 'Regular User'

    email = models.EmailField(unique=True, max_length=255)
    full_name = models.CharField(max_length=255)
    role = models.CharField(
        max_length=20,
        choices=RoleChoices.choices,
        default=RoleChoices.USER
    )
    date_joined = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)  # Used for soft delete
    is_staff = models.BooleanField(default=False)  # For Django admin

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    EMAIL_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        db_table = 'auth_user'
        ordering = ['-date_joined']
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return self.email

    def is_admin(self):
        return self.role == self.RoleChoices.ADMIN

    @property
    def is_regular_user(self):
        return self.role == self.RoleChoices.USER
