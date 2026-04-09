from rest_framework import permissions

class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.role == 'admin' and 
            request.user.is_active
        )

class IsTaskAssignee(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # obj is assumed to be a Task instance
        return obj.assigned_to == request.user

class IsTaskCommentAuthor(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # obj is assumed to be a Comment instance
        return obj.author == request.user

class IsAdminOrTaskAssignee(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        return obj.assigned_to == request.user
