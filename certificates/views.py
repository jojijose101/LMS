from datetime import date
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Certificate
from .serializers import CertificateSerializer, CertificateIssueSerializer
from .utils import (
    generate_certificate_number,
    is_student_eligible_for_certificate,
    get_course_completion_summary,
)
from accounts.models import User
from courses.models import Course
from accounts.permissions import IsAdminUserRole, IsStudentUserRole
from auditlog_app.utils import create_audit_log


class AdminCertificateListAPIView(generics.ListAPIView):
    serializer_class = CertificateSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = Certificate.objects.select_related(
            "student", "course", "issued_by"
        ).order_by("-created_at")

        student_id = self.request.query_params.get("student")
        course_id = self.request.query_params.get("course")
        status_param = self.request.query_params.get("status")

        if student_id:
            queryset = queryset.filter(student_id=student_id)
        if course_id:
            queryset = queryset.filter(course_id=course_id)
        if status_param:
            queryset = queryset.filter(status=status_param)

        return queryset


class AdminIssueCertificateAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def post(self, request):
        serializer = CertificateIssueSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        student = get_object_or_404(
            User, id=serializer.validated_data["student"], role="student"
        )
        course = get_object_or_404(Course, id=serializer.validated_data["course"])

        if not is_student_eligible_for_certificate(student, course):
            summary = get_course_completion_summary(student, course)
            return Response(
                {
                    "detail": "Student is not eligible for certificate yet.",
                    "completion_summary": summary,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        certificate, created = Certificate.objects.get_or_create(
            student=student,
            course=course,
            defaults={
                "certificate_number": generate_certificate_number(course.id),
                "issued_by": request.user,
                "issue_date": date.today(),
                "status": "issued",
                "remarks": serializer.validated_data.get("remarks", ""),
            },
        )

        if not created:
            if certificate.status == "revoked":
                certificate.status = "issued"
                certificate.issued_by = request.user
                certificate.issue_date = date.today()
                certificate.remarks = serializer.validated_data.get(
                    "remarks", certificate.remarks
                )
                certificate.save()

        create_audit_log(
            user=request.user,
            action="issued_certificate",
            target_model="Certificate",
            target_id=certificate.id,
            metadata={
                "student_id": str(student.id),
                "course_id": str(course.id),
                "certificate_number": certificate.certificate_number,
            },
        )

        return Response(
            {
                "created": created,
                "certificate": CertificateSerializer(certificate).data,
            },
            status=status.HTTP_200_OK,
        )


class AdminRevokeCertificateAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def post(self, request, certificate_id):
        certificate = get_object_or_404(Certificate, id=certificate_id)

        certificate.status = "revoked"
        certificate.issued_by = request.user
        certificate.remarks = request.data.get("remarks", certificate.remarks)
        certificate.save(update_fields=["status", "issued_by", "remarks", "updated_at"])
        create_audit_log(
            user=request.user,
            action="revoked_certificate",
            target_model="Certificate",
            target_id=certificate.id,
            metadata={"remarks": certificate.remarks},
        )

        return Response(
            {
                "detail": "Certificate revoked successfully.",
                "certificate": CertificateSerializer(certificate).data,
            }
        )


class AdminReissueCertificateAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def post(self, request, certificate_id):
        certificate = get_object_or_404(Certificate, id=certificate_id)

        if not is_student_eligible_for_certificate(
            certificate.student, certificate.course
        ):
            summary = get_course_completion_summary(
                certificate.student, certificate.course
            )
            return Response(
                {
                    "detail": "Student is not currently eligible for reissue.",
                    "completion_summary": summary,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        certificate.status = "issued"
        certificate.issued_by = request.user
        certificate.issue_date = date.today()
        certificate.remarks = request.data.get("remarks", certificate.remarks)
        certificate.save(
            update_fields=["status", "issued_by", "issue_date", "remarks", "updated_at"]
        )

        return Response(
            {
                "detail": "Certificate reissued successfully.",
                "certificate": CertificateSerializer(certificate).data,
            }
        )


class StudentMyCertificateListAPIView(generics.ListAPIView):
    serializer_class = CertificateSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        return (
            Certificate.objects.filter(student=self.request.user, status="issued")
            .select_related("student", "course", "issued_by")
            .order_by("-issue_date")
        )


class StudentCourseCompletionAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get(self, request, course_id):
        course = get_object_or_404(Course, id=course_id)
        summary = get_course_completion_summary(request.user, course)

        certificate = Certificate.objects.filter(
            student=request.user, course=course, status="issued"
        ).first()

        return Response(
            {
                "completion_summary": summary,
                "has_certificate": certificate is not None,
                "certificate": (
                    CertificateSerializer(certificate).data if certificate else None
                ),
            }
        )
