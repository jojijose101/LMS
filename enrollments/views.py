from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import Enrollment
from .serializers import EnrollmentSerializer
from accounts.permissions import IsAdminUserRole


class AdminEnrollmentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        return Enrollment.objects.select_related('student', 'course', 'enrolled_by').order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(enrolled_by=self.request.user)


class AdminEnrollmentRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Enrollment.objects.select_related('student', 'course', 'enrolled_by')
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]