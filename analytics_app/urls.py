from django.urls import path
from .views import (
    AdminDashboardAPIView,
    TrainerDashboardAPIView,
    StudentDashboardAPIView,
    TrainerStudentSummaryAPIView,
    StudentCourseProgressSummaryAPIView,
)

urlpatterns = [
    path('admin/dashboard/', AdminDashboardAPIView.as_view(), name='admin-dashboard'),
    path('trainer/dashboard/', TrainerDashboardAPIView.as_view(), name='trainer-dashboard'),
    path('trainer/students/summary/', TrainerStudentSummaryAPIView.as_view(), name='trainer-student-summary'),
    path('student/dashboard/', StudentDashboardAPIView.as_view(), name='student-dashboard'),
    path('student/course-progress-summary/', StudentCourseProgressSummaryAPIView.as_view(), name='student-course-progress-summary'),
]