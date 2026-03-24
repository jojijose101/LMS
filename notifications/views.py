from django.utils import timezone
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Announcement, Notification
from .serializers import AnnouncementSerializer, NotificationSerializer
from .utils import create_notifications_for_announcement
from accounts.permissions import IsAdminUserRole, IsTrainerUserRole, IsStudentUserRole
from batches.models import Batch
from django.core.cache import cache


class AdminAnnouncementListCreateAPIView(generics.ListCreateAPIView):
    queryset = Announcement.objects.select_related(
        'created_by', 'course', 'batch'
    ).all().order_by('-created_at')
    serializer_class = AnnouncementSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def perform_create(self, serializer):
        announcement = serializer.save(created_by=self.request.user)
        create_notifications_for_announcement(announcement)

class AdminAnnouncementRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Announcement.objects.select_related(
        'created_by', 'course', 'batch'
    ).all()
    serializer_class = AnnouncementSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

class TrainerAnnouncementListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = AnnouncementSerializer
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get_queryset(self):
        return Announcement.objects.filter(
            created_by=self.request.user,
            is_active=True
        ).select_related('created_by', 'course', 'batch').order_by('-created_at')

    def perform_create(self, serializer):
        batch = serializer.validated_data.get('batch')
        audience_type = serializer.validated_data.get('audience_type')

        if audience_type != 'batch':
            raise ValueError("Trainers can only create batch announcements.")

        if not batch:
            raise ValueError("Batch is required.")

        if batch.trainer_id != self.request.user.id:
            raise ValueError("You can only create announcements for your own batch.")

        announcement = serializer.save(created_by=self.request.user)
        create_notifications_for_announcement(announcement)

class MyNotificationListAPIView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(
            user=self.request.user
        ).order_by('-created_at')

    
class MyUnreadNotificationCountAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cache_key = f"user_unread_notifications_{request.user.id}"
        cached = cache.get(cache_key)
        if cached is not None:
            return Response({"unread_count": cached})

        unread_count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()

        cache.set(cache_key, unread_count, timeout=120)
        return Response({"unread_count": unread_count})
    
class MarkNotificationReadAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, notification_id):
        try:
            notification = Notification.objects.get(
                id=notification_id,
                user=request.user
            )
        except Notification.DoesNotExist:
            return Response({"detail": "Notification not found."}, status=status.HTTP_404_NOT_FOUND)

        if not notification.is_read:
            notification.is_read = True
            notification.read_at = timezone.now()
            notification.save(update_fields=['is_read', 'read_at', 'updated_at'])
        
        cache.delete(f"user_unread_notifications_{request.user.id}")

        return Response({"detail": "Notification marked as read."})
    
class MarkAllNotificationsReadAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        unread_qs = Notification.objects.filter(
            user=request.user,
            is_read=False
        )

        unread_qs.update(
            is_read=True,
            read_at=timezone.now()
        )

        cache.delete(f"user_unread_notifications_{request.user.id}")

        return Response({"detail": "All notifications marked as read."})
