from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import User, Task, Comment
from .serializers import (
    UserSerializer, TaskSerializer, CommentSerializer, 
    TaskStatusUpdateSerializer, UserRegisterSerializer
)
from .permissions import IsAdminUser, IsTaskAssignee, IsAdminOrTaskAssignee
from .filters import TaskFilter


class UserViewSet(viewsets.ModelViewSet):
    # Only admins should touch this
    queryset = User.objects.all().order_by('-date_joined')
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminUser]

    @action(detail=True, methods=['patch'], url_path='soft-delete')
    def soft_delete(self, request, pk=None):
        # Just a toggle, keep the data for history
        user = self.get_object()
        user.is_active = False
        user.save()
        return Response({'status': 'user soft deleted'}, status=status.HTTP_200_OK)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    filterset_class = TaskFilter
    ordering_fields = ['created_at', 'status']

    def get_queryset(self):
        # Admins see everything, Users only see their own tasks
        user = self.request.user
        if user.role == 'admin':
            return Task.objects.all().prefetch_related('comments', 'assigned_to')
        return Task.objects.filter(assigned_to=user).prefetch_related('comments', 'assigned_to')

    def get_permissions(self):
        """
        Specify permissions based on action.
        """
        if self.action in ['create', 'destroy']:
            # Only Admins can create or delete tasks
            return [permissions.IsAuthenticated(), IsAdminUser()]
        if self.action in ['update', 'partial_update']:
            # Admins can update any; users can only update if assigned(logic in serializer/view)
            # Actually use a custom permission for object-level check
            return [permissions.IsAuthenticated(), IsAdminOrTaskAssignee()]
        # List and Retrive depend on get_queryset and IsAuthenticated
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        # Admin creates the task
        serializer.save()

    @action(detail=True, methods=['patch'], url_path='status', url_name='status', permission_classes=[permissions.IsAuthenticated, IsTaskAssignee])
    def update_status(self, request, pk=None):
        # Patching just the status field
        task = self.get_object()
        serializer = TaskStatusUpdateSerializer(task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], url_path='comments', url_name='add-comment', permission_classes=[permissions.IsAuthenticated, IsTaskAssignee])
    def add_comment(self, request, pk=None):
        task = self.get_object()
        serializer = CommentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user, task=task)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'], url_path='view-comments', url_name='list-comments', permission_classes=[permissions.IsAuthenticated, IsAdminOrTaskAssignee])
    def list_comments(self, request, pk=None):
        task = self.get_object()
        comments = task.comments.all().select_related('author')
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)
