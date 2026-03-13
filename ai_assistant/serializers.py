from rest_framework import serializers
from .models import CourseAIAgent, AIDocumentSource, AIConversation, AIMessage


class CourseAIAgentSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source='course.title', read_only=True)

    class Meta:
        model = CourseAIAgent
        fields = [
            'id',
            'course',
            'course_title',
            'name',
            'description',
            'provider',
            'model_name',
            'system_prompt',
            'is_active',
            'created_at',
            'updated_at',
        ]


class AIDocumentSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIDocumentSource
        fields = [
            'id',
            'agent',
            'title',
            'source_type',
            'file',
            'raw_text',
            'extracted_text',
            'processing_status',
            'is_active',
            'created_at',
            'updated_at',
        ]


class AIMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIMessage
        fields = [
            'id',
            'conversation',
            'role',
            'content',
            'tokens_used',
            'created_at',
            'updated_at',
        ]


class AIConversationSerializer(serializers.ModelSerializer):
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    course_title = serializers.CharField(source='agent.course.title', read_only=True)
    messages = AIMessageSerializer(many=True, read_only=True)

    class Meta:
        model = AIConversation
        fields = [
            'id',
            'student',
            'agent',
            'agent_name',
            'course_title',
            'title',
            'is_active',
            'messages',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['student']