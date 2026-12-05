
from rest_framework.permissions import BasePermission


class CanUpdateReport(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        return (
            user.is_authenticated
            and (
                user.role in ['ADMIN', 'TEAM']
                or user.is_staff
                or user.is_superuser
            )
        )
class IsAdminRole(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        return (
            user.is_authenticated
            and (
                user.role == 'ADMIN'
                or user.is_staff
                or user.is_superuser
            )
        )

    def has_object_permission(self, request, view, obj):
        user = request.user

        # Administrators can update any report
        if user.role == 'ADMIN' or user.is_staff or user.is_superuser:
            return True

        # Response team members can update reports assigned to them
        if user.role == 'TEAM':
            return obj.assigned_to == user

        return False

#prevents residents and administators from accessing the team dashboard endpoint

class IsTeamMember(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == 'TEAM'
        )
