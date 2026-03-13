from rest_framework import serializers
from .models import Enrollment
from accounts.serializers import UserSerializer
from courses.serializers import CourseDetailSerializer as CourseSerializer


class EnrollmentSerializer(serializers.ModelSerializer):
    student_details = UserSerializer(source='student', read_only=True)
    course_details = CourseSerializer(source='course', read_only=True)
    enrolled_by_name = serializers.CharField(source='enrolled_by.full_name', read_only=True)

    class Meta:
        model = Enrollment
        fields = [
            'id',
            'student',
            'student_details',
            'course',
            'course_details',
            'status',
            'access_start',
            'access_end',
            'enrolled_by',
            'enrolled_by_name',
            'payment_reference',
            'remarks',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['enrolled_by']