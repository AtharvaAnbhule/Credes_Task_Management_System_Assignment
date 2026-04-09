

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend

from ..models import User, Task, Comment
from ..serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserSerializer,
    UserDetailSerializer,
    TaskSerializer,
    TaskCreateSerializer,
    TaskUpdateStatusSerializer,
    CommentSerializer,
    CommentCreateSerializer,
)
from ..permissions import (
    IsActiveUser,
    IsAdminUserRole,
    IsTaskAssignee,
    IsTaskAuthor,
)


class AuthViewSet(viewsets.ViewSet):
   
    permission_classes = [AllowAny]

    @action(detail=False, methods=['post'], url_path='register')
    def register(self, request):
     
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {'message': 'User registered successfully', 'user': UserSerializer(user).data},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='login')
    def login(self, request):
       
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            
            user = authenticate(request, email=email, password=password)
            
            if user is None:
                return Response(
                    {'error': 'Invalid email or password'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            if not user.is_active:
                return Response(
                    {'error': 'Your account is inactive'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            refresh = RefreshToken.for_user(user)
            return Response({
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'user': UserSerializer(user).data
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='refresh')
    def refresh_token(self, request):
      
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response(
                {'error': 'Refresh token is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            refresh = RefreshToken(refresh_token)
            return Response({
                'access': str(refresh.access_token)
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {'error': 'Invalid refresh token'},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsActiveUser, IsAdminUserRole]
    lookup_field = 'pk'

    @action(detail=True, methods=['patch'], url_path='soft-delete')
    def soft_delete(self, request, pk=None):
       
        user = self.get_object()
        user.is_active = False
        user.save()
        return Response(
            {'message': 'User deactivated successfully', 'user': UserSerializer(user).data},
            status=status.HTTP_200_OK
        )


class TaskViewSet(viewsets.ModelViewSet):
   
    permission_classes = [IsActiveUser]
    serializer_class = TaskSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status', 'assigned_to']
    search_fields = ['title', 'description']
    pagination_class = None  # Can be set to PageNumberPagination

    def get_queryset(self):
      
        queryset = Task.objects.all().select_related('assigned_to')
        
        user = self.request.user
        if user.is_admin():
            return queryset
        
        return queryset.filter(assigned_to=user)

    def get_serializer_class(self):
        if self.action == 'create':
            return TaskCreateSerializer
        if self.action == 'partial_update' and self.request.method == 'PATCH':
            # Check if only updating status
            if 'status' in self.request.data and len(self.request.data) == 1:
                return TaskUpdateStatusSerializer
        return TaskSerializer

    def get_permissions(self):
        if self.action == 'create':
            permission_classes = [IsActiveUser, IsAdminUserRole]
        elif self.action == 'destroy':
            permission_classes = [IsActiveUser, IsAdminUserRole]
        elif self.action == 'partial_update':
            # Check if updating status (user) or full update (admin)
            if 'status' in self.request.data and len(self.request.data) == 1:
                permission_classes = [IsActiveUser, IsTaskAssignee]
            else:
                permission_classes = [IsActiveUser, IsAdminUserRole]
        else:
            permission_classes = [IsActiveUser]
        
        return [permission() for permission in permission_classes]

    def create(self, request, *args, **kwargs):
        if not request.user.is_admin():
            return Response(
                {'error': 'Admin access required to create tasks'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().create(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_admin():
            return Response(
                {'error': 'Admin access required to delete tasks'},
                status=status.HTTP_403_FORBIDDEN
            )
        return super().destroy(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
       
        task = self.get_object()
        
        if 'status' in request.data and len(request.data) == 1:
            if task.assigned_to != request.user:
                return Response(
                    {'error': 'You can only update status of your assigned tasks'},
                    status=status.HTTP_403_FORBIDDEN
                )
        else:
            if not request.user.is_admin():
                return Response(
                    {'error': 'Admin access required to update task details'},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        return super().partial_update(request, *args, **kwargs)


class CommentViewSet(viewsets.ModelViewSet):
   
    permission_classes = [IsActiveUser]
    serializer_class = CommentSerializer
    lookup_url_kwarg = 'comment_id'

    def get_queryset(self):
       
        task_id = self.kwargs.get('task_id')
        queryset = Comment.objects.filter(task_id=task_id).select_related('author', 'task')
        
        user = self.request.user
        if user.is_admin():
            return queryset
        
        task = Task.objects.filter(id=task_id, assigned_to=user).first()
        if task:
            return queryset
        
        return queryset.none()

    def get_serializer_class(self):
        if self.action == 'create':
            return CommentCreateSerializer
        return CommentSerializer

    def create(self, request, *args, **kwargs):
        task_id = kwargs.get('task_id')
        
        try:
            task = Task.objects.get(id=task_id)
        except Task.DoesNotExist:
            return Response(
                {'error': 'Task not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if not request.user.is_admin() and task.assigned_to != request.user:
            return Response(
                {'error': 'You can only comment on your assigned tasks'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            comment = serializer.save(task=task, author=request.user)
            return Response(
                CommentSerializer(comment).data,
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
