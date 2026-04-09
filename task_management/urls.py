

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api.views import AuthViewSet, UserViewSet, TaskViewSet, CommentViewSet

router = DefaultRouter()

router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', UserViewSet, basename='user')
router.register(r'tasks', TaskViewSet, basename='task')

def include_comments_urls():
    tasks_router = DefaultRouter()
    tasks_router.register(
        r'comments',
        CommentViewSet,
        basename='comment'
    )
    return tasks_router.urls

urlpatterns = [
    path('', include(router.urls)),
    path('tasks/<int:task_id>/', include(include_comments_urls())),
]
