from rest_framework import serializers


class AdminDashboardSerializer(serializers.Serializer):
    total_students = serializers.IntegerField()
    total_trainers = serializers.IntegerField()
    total_courses = serializers.IntegerField()
    total_published_courses = serializers.IntegerField()
    total_active_enrollments = serializers.IntegerField()
    total_batches = serializers.IntegerField()
    blocked_students = serializers.IntegerField()
    recent_students = serializers.ListField()
    recent_enrollments = serializers.ListField()


class TrainerDashboardSerializer(serializers.Serializer):
    total_batches = serializers.IntegerField()
    total_students = serializers.IntegerField()
    total_active_students = serializers.IntegerField()
    batches = serializers.ListField()
    recent_progress = serializers.ListField()


class StudentDashboardSerializer(serializers.Serializer):
    total_active_courses = serializers.IntegerField()
    total_completed_lessons = serializers.IntegerField()
    total_in_progress_lessons = serializers.IntegerField()
    recent_progress = serializers.ListField()
    expiring_courses = serializers.ListField()