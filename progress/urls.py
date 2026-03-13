from django.urls import path
from .views import (
    StudentLessonProgressUpsertAPIView,
    StudentLessonProgressListAPIView,
)

urlpatterns = [
    path('student/lesson-progress/', StudentLessonProgressUpsertAPIView.as_view(), name='student-lesson-progress-upsert'),
    path('student/lesson-progress/list/', StudentLessonProgressListAPIView.as_view(), name='student-lesson-progress-list'),
]