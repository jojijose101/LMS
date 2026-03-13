from django.urls import path
from .views import (
    AdminCertificateListAPIView,
    AdminIssueCertificateAPIView,
    AdminRevokeCertificateAPIView,
    AdminReissueCertificateAPIView,
    StudentMyCertificateListAPIView,
    StudentCourseCompletionAPIView,
)

urlpatterns = [
    path('admin/certificates/', AdminCertificateListAPIView.as_view(), name='admin-certificate-list'),
    path('admin/certificates/issue/', AdminIssueCertificateAPIView.as_view(), name='admin-certificate-issue'),
    path('admin/certificates/<uuid:certificate_id>/revoke/', AdminRevokeCertificateAPIView.as_view(), name='admin-certificate-revoke'),
    path('admin/certificates/<uuid:certificate_id>/reissue/', AdminReissueCertificateAPIView.as_view(), name='admin-certificate-reissue'),

    path('student/certificates/', StudentMyCertificateListAPIView.as_view(), name='student-my-certificates'),
    path('student/courses/<uuid:course_id>/completion/', StudentCourseCompletionAPIView.as_view(), name='student-course-completion'),
]

