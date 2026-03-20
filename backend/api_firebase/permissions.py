from rest_framework import permissions

class IsINstructor(permissions.BasePermission): 
    """
    permitir el acceso unicamente a los usuarios con rol de instructor
    """
    def has_permission(self, request, view):
        return bool (request.user and request.user.rol == 'instructor')