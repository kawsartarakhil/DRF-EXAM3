from rest_framework.permissions import BasePermission

class is_Course_owner(BasePermission):
    def has_permission(self, request, view):
        return request.user.isAuthenticated and request.user.course


class is_super_user(BasePermission):
    def has_permission(self, request, view):
        return request.user.isAuthenticated and request.user.is_superuser