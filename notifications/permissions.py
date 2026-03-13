from rest_framework.permissions import BasePermission
from batches.models import Batch


class CanTrainerCreateBatchAnnouncement(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'trainer'