from rest_framework import serializers
from .models import Course, Module, Lesson, LessonVideo, LessonResource
from core.validators import validate_file_extension, validate_file_size

class NestedLessonVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonVideo
        fields = [
            'id',
            'streaming_url',
            'duration_seconds',
            'is_downloadable',
        ]


class NestedLessonResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonResource
        fields = [
            'id',
            'title',
            'resource_type',
            'file',
            'is_downloadable',
        ]


class NestedLessonSerializer(serializers.ModelSerializer):
    video = NestedLessonVideoSerializer(read_only=True)
    resources = NestedLessonResourceSerializer(many=True, read_only=True)

    class Meta:
        model = Lesson
        fields = [
            'id',
            'title',
            'lesson_type',
            'description',
            'order',
            'is_preview',
            'is_active',
            'duration_seconds',
            'video',
            'resources',
        ]


class NestedModuleSerializer(serializers.ModelSerializer):
    lessons = NestedLessonSerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = [
            'id',
            'title',
            'description',
            'order',
            'is_active',
            'lessons',
        ]


class CourseDetailSerializer(serializers.ModelSerializer):
    modules = NestedModuleSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)

    class Meta:
        model = Course
        fields = [
            'id',
            'title',
            'slug',
            'description',
            'thumbnail',
            'status',
            'is_published',
            'created_by',
            'created_by_name',
            'modules',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_by']



class AdminCourseCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = [
            'id',
            'title',
            'slug',
            'description',
            'thumbnail',
            'status',
            'is_published',
        ]

    def validate_slug(self, value):
        qs = Course.objects.filter(slug=value)
        if self.instance:
            qs = qs.exclude(id=self.instance.id)
        if qs.exists():
            raise serializers.ValidationError("A course with this slug already exists.")
        return value


class ModuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Module
        fields = [
            'id',
            'course',
            'title',
            'description',
            'order',
            'is_active',
            'created_at',
            'updated_at',
        ]

    def validate(self, attrs):
        course = attrs.get('course') or getattr(self.instance, 'course', None)
        order = attrs.get('order')

        if course and order is not None:
            qs = Module.objects.filter(course=course, order=order)
            if self.instance:
                qs = qs.exclude(id=self.instance.id)
            if qs.exists():
                raise serializers.ValidationError({"order": "This module order already exists in the course."})
        return attrs


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = [
            'id',
            'module',
            'title',
            'lesson_type',
            'description',
            'order',
            'is_preview',
            'is_active',
            'duration_seconds',
            'created_at',
            'updated_at',
        ]

    def validate(self, attrs):
        module = attrs.get('module') or getattr(self.instance, 'module', None)
        order = attrs.get('order')

        if module and order is not None:
            qs = Lesson.objects.filter(module=module, order=order)
            if self.instance:
                qs = qs.exclude(id=self.instance.id)
            if qs.exists():
                raise serializers.ValidationError({"order": "This lesson order already exists in the module."})
        return attrs


class LessonVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonVideo
        fields = [
            'id',
            'lesson',
            'video_file',
            'streaming_url',
            'duration_seconds',
            'is_downloadable',
            'created_at',
            'updated_at',
        ]

    def validate(self, attrs):
        lesson = attrs.get('lesson') or getattr(self.instance, 'lesson', None)
        if lesson:
            if lesson.lesson_type not in ['video', 'mixed']:
                raise serializers.ValidationError("Video can only be attached to video or mixed lessons.")
        return attrs


class LessonResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = LessonResource
        fields = [
            'id',
            'lesson',
            'title',
            'resource_type',
            'file',
            'is_downloadable',
            'created_at',
            'updated_at',
        ]

    def validate_file(self, value):
        if value:
            validate_file_extension(value, ['.pdf', '.doc', '.docx', '.ppt', '.pptx', '.txt'])
            validate_file_size(value, max_mb=50)
        return value