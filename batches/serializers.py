from rest_framework import serializers
from .models import Batch, BatchStudent
from accounts.models import User
from courses.models import Course
from accounts.serializers import UserSerializer
from courses.serializers import CourseDetailSerializer
from django.utils import timezone
from enrollments.models import Enrollment


class BatchSerializer(serializers.ModelSerializer):
    trainer_name = serializers.CharField(source='trainer.full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)

    class Meta:
        model = Batch
        fields = [
            'id',
            'name',
            'course',
            'course_title',
            'trainer',
            'trainer_name',
            'start_date',
            'end_date',
            'is_active',
            'created_at',
            'updated_at',
        ]

    def validate_trainer(self, value):
        if value.role != 'trainer':
            raise serializers.ValidationError("Selected user is not a trainer.")
        return value


class BatchStudentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_email = serializers.CharField(source='student.email', read_only=True)
    batch_name = serializers.CharField(source='batch.name', read_only=True)

    class Meta:
        model = BatchStudent
        fields = [
            'id',
            'batch',
            'batch_name',
            'student',
            'student_name',
            'student_email',
            'joined_at',
            'created_at',
            'updated_at',
        ]

    def validate_student(self, value):
        if value.role != 'student':
            raise serializers.ValidationError("Selected user is not a student.")
        return value

    def validate(self, attrs):
        batch = attrs.get('batch')
        student = attrs.get('student')

        today = timezone.now().date()

        has_enrollment = Enrollment.objects.filter(
            student=student,
            course=batch.course,
            status='active',
            access_start__lte=today,
            access_end__gte=today
        ).exists()

        if not has_enrollment:
            raise serializers.ValidationError(
                "Student does not have an active enrollment for this batch course."
            )

        return attrs


class TrainerBatchDetailSerializer(serializers.ModelSerializer):
    course = CourseDetailSerializer(read_only=True)
    trainer = UserSerializer(read_only=True)
    batch_students = BatchStudentSerializer(many=True, read_only=True)

    class Meta:
        model = Batch
        fields = [
            'id',
            'name',
            'course',
            'trainer',
            'start_date',
            'end_date',
            'is_active',
            'batch_students',
            'created_at',
            'updated_at',
        ]