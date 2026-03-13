from django.urls import path
from .views import (
    AdminAnnouncementListCreateAPIView,
    AdminAnnouncementRetrieveUpdateAPIView,
    TrainerAnnouncementListCreateAPIView,
    MyNotificationListAPIView,
    MyUnreadNotificationCountAPIView,
    MarkNotificationReadAPIView,
    MarkAllNotificationsReadAPIView,
)

urlpatterns = [
    path('admin/announcements/', AdminAnnouncementListCreateAPIView.as_view(), name='admin-announcement-list-create'),
    path('admin/announcements/<uuid:pk>/', AdminAnnouncementRetrieveUpdateAPIView.as_view(), name='admin-announcement-detail'),

    path('trainer/announcements/', TrainerAnnouncementListCreateAPIView.as_view(), name='trainer-announcement-list-create'),

    path('notifications/', MyNotificationListAPIView.as_view(), name='my-notifications'),
    path('notifications/unread-count/', MyUnreadNotificationCountAPIView.as_view(), name='my-unread-notification-count'),
    path('notifications/<uuid:notification_id>/read/', MarkNotificationReadAPIView.as_view(), name='mark-notification-read'),
    path('notifications/read-all/', MarkAllNotificationsReadAPIView.as_view(), name='mark-all-notifications-read'),
]