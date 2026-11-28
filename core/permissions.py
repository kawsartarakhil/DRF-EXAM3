from rest_framework.permissions import BasePermission

class is_superuser(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_superuser

class IslessonOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.course.author == request.user or request.user.is_superuser


class IsCourseOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.author == request.user or request.user.is_superuser

class IsPaymentOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user or request.user.is_superuser
