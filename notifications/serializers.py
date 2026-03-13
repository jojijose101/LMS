from rest_framework import serializers
from .models import Announcement, Notification


class AnnouncementSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    batch_name = serializers.CharField(source='batch.name', read_only=True)

    class Meta:
        model = Announcement
        fields = [
            'id',
            'created_by',
            'created_by_name',
            'title',
            'message',
            'audience_type',
            'course',
            'course_title',
            'batch',
            'batch_name',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_by']

    def validate(self, attrs):
        audience_type = attrs.get('audience_type')
        course = attrs.get('course')
        batch = attrs.get('batch')

        if audience_type == 'course' and not course:
            raise serializers.ValidationError({"course": "Course is required for course announcements."})

        if audience_type == 'batch' and not batch:
            raise serializers.ValidationError({"batch": "Batch is required for batch announcements."})

        if audience_type == 'global':
            attrs['course'] = None
            attrs['batch'] = None

        return attrs


class NotificationSerializer(serializers.ModelSerializer):
    announcement_id = serializers.UUIDField(source='announcement.id', read_only=True)

    class Meta:
        model = Notification
        fields = [
            'id',
            'announcement_id',
            'title',
            'message',
            'is_read',
            'read_at',
            'created_at',
            'updated_at',
        ]