
from rest_framework.permissions import BasePermission
from ..models import User


class IsActiveUser(BasePermission):
    
    message = 'Your account is inactive. Please contact support.'

    def has_permission(self, request, view):
       
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_active


class IsAdminUserRole(BasePermission):
    
    message = 'Admin access required.'

    def has_permission(self, request, view):
        
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_active and request.user.is_admin()


class IsTaskAssignee(BasePermission):
   
    message = 'You do not have permission to access this task.'

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        return obj.assigned_to == request.user


class IsTaskAuthor(BasePermission):
   
    message = 'You do not have permission to modify this comment.'

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        return obj.author == request.user
