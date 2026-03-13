from django.urls import path
from .views import (
    AdminEnrollmentListCreateAPIView,
    AdminEnrollmentRetrieveUpdateAPIView,
)

urlpatterns = [
    path('admin/enrollments/', AdminEnrollmentListCreateAPIView.as_view(), name='admin-enrollment-list-create'),
    path('admin/enrollments/<uuid:pk>/', AdminEnrollmentRetrieveUpdateAPIView.as_view(), name='admin-enrollment-detail'),
]