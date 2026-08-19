from rest_framework.permissions import BasePermission
from .models import Employee


class HasRole(BasePermission):
    allowed_roles = ()

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        employee = getattr(user, "employee", None)
        return employee is not None and employee.role in self.allowed_roles


class IsDocker(HasRole):
    allowed_roles = (Employee.Role.DOCKER,)

class IsForklift(HasRole):
    allowed_roles = (Employee.Role.FORKLIFT,)

class IsPicker(HasRole):
    allowed_roles = (Employee.Role.PICKER,)

class IsManager(HasRole):
    allowed_roles = (Employee.Role.MANAGER,)