from rest_framework import serializers
from .models import Assignment, AssignmentSubmission
from courses.models import Lesson
from core.validators import validate_file_extension, validate_file_size


class AssignmentSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)
    module_title = serializers.CharField(source='lesson.module.title', read_only=True)
    course_title = serializers.CharField(source='lesson.module.course.title', read_only=True)

    class Meta:
        model = Assignment
        fields = [
            'id',
            'lesson',
            'lesson_title',
            'module_title',
            'course_title',
            'title',
            'instructions',
            'due_date',
            'max_marks',
            'is_active',
            'created_at',
            'updated_at',
        ]

    def validate_lesson(self, value):
        if value.lesson_type != 'assignment':
            raise serializers.ValidationError("Assignment can only be attached to a lesson of type 'assignment'.")
        return value


class AssignmentSubmissionSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    assignment_title = serializers.CharField(source='assignment.title', read_only=True)
    course_title = serializers.CharField(source='assignment.lesson.module.course.title', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.full_name', read_only=True)

    class Meta:
        model = AssignmentSubmission
        fields = [
            'id',
            'assignment',
            'assignment_title',
            'course_title',
            'student',
            'student_name',
            'submitted_file',
            'submitted_text',
            'status',
            'marks_awarded',
            'feedback',
            'reviewed_by',
            'reviewed_by_name',
            'reviewed_at',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'student',
            'status',
            'marks_awarded',
            'feedback',
            'reviewed_by',
            'reviewed_at',
        ]


class AssignmentSubmissionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssignmentSubmission
        fields = [
            'assignment',
            'submitted_file',
            'submitted_text',
        ]

    def validate_submitted_file(self, value):
        if value:
            validate_file_extension(value, ['.pdf', '.doc', '.docx', '.txt'])
            validate_file_size(value, max_mb=20)
        return value

    def validate(self, attrs):
        submitted_file = attrs.get('submitted_file')
        submitted_text = attrs.get('submitted_text')

        if not submitted_file and not submitted_text:
            raise serializers.ValidationError("Either submitted_file or submitted_text is required.")

        return attrs


class AssignmentSubmissionReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = AssignmentSubmission
        fields = [
            'status',
            'marks_awarded',
            'feedback',
        ]

    def validate_marks_awarded(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError("Marks cannot be negative.")
        return value