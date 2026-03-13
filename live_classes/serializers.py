from rest_framework import serializers
from .models import LiveClass, LiveClassAttendance


class LiveClassSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    trainer_name = serializers.CharField(source='trainer.full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    batch_name = serializers.CharField(source='batch.name', read_only=True)

    class Meta:
        model = LiveClass
        fields = [
            'id',
            'created_by',
            'created_by_name',
            'trainer',
            'trainer_name',
            'course',
            'course_title',
            'batch',
            'batch_name',
            'title',
            'description',
            'meeting_link',
            'start_time',
            'end_time',
            'status',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_by']

    def validate(self, attrs):
        start_time = attrs.get('start_time') or getattr(self.instance, 'start_time', None)
        end_time = attrs.get('end_time') or getattr(self.instance, 'end_time', None)
        course = attrs.get('course') or getattr(self.instance, 'course', None)
        batch = attrs.get('batch') or getattr(self.instance, 'batch', None)
        trainer = attrs.get('trainer') or getattr(self.instance, 'trainer', None)

        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError({"end_time": "End time must be greater than start time."})

        if trainer and trainer.role != 'trainer':
            raise serializers.ValidationError({"trainer": "Selected user is not a trainer."})

        if batch and course and batch.course_id != course.id:
            raise serializers.ValidationError({"batch": "Selected batch does not belong to the selected course."})

        if batch and trainer and batch.trainer_id != trainer.id:
            raise serializers.ValidationError({"trainer": "Selected trainer is not assigned to the selected batch."})

        return attrs


class LiveClassAttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_email = serializers.CharField(source='student.email', read_only=True)
    live_class_title = serializers.CharField(source='live_class.title', read_only=True)

    class Meta:
        model = LiveClassAttendance
        fields = [
            'id',
            'live_class',
            'live_class_title',
            'student',
            'student_name',
            'student_email',
            'status',
            'joined_at',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['student', 'joined_at']