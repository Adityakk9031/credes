from rest_framework import serializers
from .models import User, Task, Comment


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'full_name', 'role', 'date_joined', 'is_active')
        read_only_fields = ('id', 'date_joined')


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('email', 'full_name', 'password', 'role')

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            full_name=validated_data.get('full_name', ''),
            role=validated_data.get('role', User.Role.USER)
        )
        return user


class CommentSerializer(serializers.ModelSerializer):
    author_email = serializers.EmailField(source='author.email', read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'task', 'author', 'author_email', 'text', 'created_at')
        read_only_fields = ('id', 'task', 'author', 'created_at')


class TaskSerializer(serializers.ModelSerializer):
    comments = CommentSerializer(many=True, read_only=True)
    assigned_to_email = serializers.EmailField(source='assigned_to.email', read_only=True)
    assigned_to_inactive = serializers.BooleanField(source='assigned_to.is_active', read_only=True)

    class Meta:
        model = Task
        fields = (
            'id', 'title', 'description', 'status', 
            'assigned_to', 'assigned_to_email', 'assigned_to_inactive', 
            'created_at', 'updated_at', 'comments'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def to_representation(self, instance):
        # We need to show assigned_to_inactive: true if the user is inactive
        rep = super().to_representation(instance)
        # We received is_active from the model, invert it for assigned_to_inactive
        rep['assigned_to_inactive'] = not instance.assigned_to.is_active
        return rep


class TaskStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ('status',)
