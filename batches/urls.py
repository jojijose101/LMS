from django.urls import path
from .views import (
    AdminBatchListCreateAPIView,
    AdminBatchRetrieveUpdateAPIView,
    AdminBatchStudentListCreateAPIView,
    AdminBatchStudentRetrieveAPIView,
    TrainerMyBatchesAPIView,
    TrainerMyStudentsAPIView,
    TrainerStudentProgressAPIView,
)

urlpatterns = [
    path('admin/batches/', AdminBatchListCreateAPIView.as_view(), name='admin-batch-list-create'),
    path('admin/batches/<uuid:pk>/', AdminBatchRetrieveUpdateAPIView.as_view(), name='admin-batch-detail'),

    path('admin/batch-students/', AdminBatchStudentListCreateAPIView.as_view(), name='admin-batch-student-list-create'),
    path('admin/batch-students/<uuid:pk>/', AdminBatchStudentRetrieveAPIView.as_view(), name='admin-batch-student-detail'),

    path('trainer/my-batches/', TrainerMyBatchesAPIView.as_view(), name='trainer-my-batches'),
    path('trainer/my-students/', TrainerMyStudentsAPIView.as_view(), name='trainer-my-students'),
    path('trainer/students/<uuid:student_id>/progress/', TrainerStudentProgressAPIView.as_view(), name='trainer-student-progress'),
]