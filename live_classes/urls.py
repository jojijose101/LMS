
from django.urls import path
from .views import (
    AdminLiveClassListCreateAPIView,
    AdminLiveClassRetrieveUpdateAPIView,
    TrainerLiveClassListCreateAPIView,
    TrainerLiveClassRetrieveUpdateAPIView,
    StudentLiveClassListAPIView,
    StudentLiveClassDetailAPIView,
    StudentJoinLiveClassAPIView,
    TrainerLiveClassAttendanceAPIView,
    AdminLiveClassAttendanceAPIView,
)

urlpatterns = [
    path('admin/live-classes/', AdminLiveClassListCreateAPIView.as_view(), name='admin-live-class-list-create'),
    path('admin/live-classes/<uuid:pk>/', AdminLiveClassRetrieveUpdateAPIView.as_view(), name='admin-live-class-detail'),
    path('admin/live-classes/<uuid:live_class_id>/attendance/', AdminLiveClassAttendanceAPIView.as_view(), name='admin-live-class-attendance'),

    path('trainer/live-classes/', TrainerLiveClassListCreateAPIView.as_view(), name='trainer-live-class-list-create'),
    path('trainer/live-classes/<uuid:pk>/', TrainerLiveClassRetrieveUpdateAPIView.as_view(), name='trainer-live-class-detail'),
    path('trainer/live-classes/<uuid:live_class_id>/attendance/', TrainerLiveClassAttendanceAPIView.as_view(), name='trainer-live-class-attendance'),

    path('student/live-classes/', StudentLiveClassListAPIView.as_view(), name='student-live-class-list'),
    path('student/live-classes/<uuid:live_class_id>/', StudentLiveClassDetailAPIView.as_view(), name='student-live-class-detail'),
    path('student/live-classes/<uuid:live_class_id>/join/', StudentJoinLiveClassAPIView.as_view(), name='student-live-class-join'),
]
