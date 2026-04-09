

from rest_framework import serializers
from django.contrib.auth import authenticate
from ..models import User, Task, Comment


class UserRegistrationSerializer(serializers.ModelSerializer):
   
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = ['email', 'full_name', 'password', 'password_confirm', 'role']
        extra_kwargs = {
            'role': {'required': False}
        }

    def validate(self, data):
        if data['password'] != data.pop('password_confirm'):
            raise serializers.ValidationError({
                'password': 'Passwords do not match.'
            })
        return data

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
   
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserSerializer(serializers.ModelSerializer):
  
    class Meta:
        model = User
        fields = ['id', 'email', 'full_name', 'role', 'date_joined', 'is_active']
        read_only_fields = ['id', 'date_joined', 'is_active']


class UserDetailSerializer(UserSerializer):
  
    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + ['is_superuser', 'is_staff']
        read_only_fields = UserSerializer.Meta.read_only_fields + ['is_superuser', 'is_staff']


class TaskSerializer(serializers.ModelSerializer):
    
    assigned_to_user = serializers.SerializerMethodField()
    assigned_to_inactive = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status',
            'assigned_to', 'assigned_to_user', 'assigned_to_inactive',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'assigned_to_user', 'assigned_to_inactive']

    def get_assigned_to_user(self, obj):
        if obj.assigned_to:
            return UserSerializer(obj.assigned_to).data
        return None

    def get_assigned_to_inactive(self, obj):
        if obj.assigned_to:
            return not obj.assigned_to.is_active
        return False

    def validate_status(self, value):
        if self.instance:
            current_status = self.instance.status
            if not self.instance.can_transition_to(value):
                valid_transitions = Task.get_valid_transitions(current_status)
                raise serializers.ValidationError(
                    f'Cannot transition from {current_status} to {value}. '
                    f'Valid transitions: {valid_transitions}'
                )
        return value


class TaskCreateSerializer(serializers.ModelSerializer):
   
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to']

    def validate_assigned_to(self, value):
        if not value.is_active:
            raise serializers.ValidationError(
                'Cannot assign tasks to inactive users.'
            )
        return value


class TaskUpdateStatusSerializer(serializers.ModelSerializer):
   
    class Meta:
        model = Task
        fields = ['status']

    def validate_status(self, value):
        current_status = self.instance.status
        if not self.instance.can_transition_to(value):
            valid_transitions = Task.get_valid_transitions(current_status)
            raise serializers.ValidationError(
                f'Cannot transition from {current_status} to {value}. '
                f'Valid transitions: {valid_transitions}'
            )
        return value


class CommentSerializer(serializers.ModelSerializer):
   
    author = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'task', 'author', 'text', 'created_at']
        read_only_fields = ['id', 'author', 'created_at']


class CommentCreateSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Comment
        fields = ['text']
