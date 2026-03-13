from rest_framework import serializers
from .models import Certificate


class CertificateSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_email = serializers.CharField(source='student.email', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    issued_by_name = serializers.CharField(source='issued_by.full_name', read_only=True)

    class Meta:
        model = Certificate
        fields = [
            'id',
            'student',
            'student_name',
            'student_email',
            'course',
            'course_title',
            'certificate_number',
            'issued_by',
            'issued_by_name',
            'issue_date',
            'status',
            'file',
            'remarks',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'certificate_number',
            'issued_by',
            'issue_date',
        ]


class CertificateIssueSerializer(serializers.Serializer):
    student = serializers.UUIDField()
    course = serializers.UUIDField()
    remarks = serializers.CharField(required=False, allow_blank=True)