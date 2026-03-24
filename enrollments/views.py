from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Enrollment
from .serializers import EnrollmentSerializer
from accounts.permissions import IsAdminUserRole
from auditlog_app.utils import create_audit_log
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend

class AdminEnrollmentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'course', 'student']
    search_fields = ['student_full_name', 'studentemail', 'course_title']
    ordering_fields = ['created_at', 'access_end']
    ordering = ['-created_at']

    def get_queryset(self):
        return Enrollment.objects.select_related('student', 'course', 'enrolled_by')


class AdminEnrollmentRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Enrollment.objects.select_related('student', 'course', 'enrolled_by')
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]