from django.urls import path
from .views import (
    AdminAssignmentListCreateAPIView,
    AdminAssignmentRetrieveUpdateAPIView,
    StudentAssignmentListAPIView,
    StudentAssignmentSubmissionCreateAPIView,
    StudentMySubmissionListAPIView,
    TrainerSubmissionListAPIView,
    TrainerReviewSubmissionAPIView,
    AdminSubmissionListAPIView,
    AdminReviewSubmissionAPIView,
)

urlpatterns = [
    path('admin/assignments/', AdminAssignmentListCreateAPIView.as_view(), name='admin-assignment-list-create'),
    path('admin/assignments/<uuid:pk>/', AdminAssignmentRetrieveUpdateAPIView.as_view(), name='admin-assignment-detail'),

    path('student/assignments/', StudentAssignmentListAPIView.as_view(), name='student-assignment-list'),
    path('student/assignment-submissions/create/', StudentAssignmentSubmissionCreateAPIView.as_view(), name='student-assignment-submission-create'),
    path('student/assignment-submissions/', StudentMySubmissionListAPIView.as_view(), name='student-my-submissions'),

    path('trainer/assignment-submissions/', TrainerSubmissionListAPIView.as_view(), name='trainer-submission-list'),
    path('trainer/assignment-submissions/<uuid:submission_id>/review/', TrainerReviewSubmissionAPIView.as_view(), name='trainer-review-submission'),

    path('admin/assignment-submissions/', AdminSubmissionListAPIView.as_view(), name='admin-submission-list'),
    path('admin/assignment-submissions/<uuid:submission_id>/review/', AdminReviewSubmissionAPIView.as_view(), name='admin-review-submission'),
]