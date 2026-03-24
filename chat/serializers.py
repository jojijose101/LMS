from rest_framework import serializers
from .models import Conversation, Message
from core.validators import validate_file_extension, validate_file_size

class ConversationSerializer(serializers.ModelSerializer):
    trainer_name = serializers.CharField(source='trainer.full_name', read_only=True)
    trainer_email = serializers.CharField(source='trainer.email', read_only=True)
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_email = serializers.CharField(source='student.email', read_only=True)
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            'id',
            'conversation_type',
            'trainer',
            'trainer_name',
            'trainer_email',
            'student',
            'student_name',
            'student_email',
            'is_active',
            'last_message',
            'created_at',
            'updated_at',
        ]

    def get_last_message(self, obj):
        last_msg = obj.messages.order_by('-created_at').first()
        if not last_msg:
            return None
        return {
            "id": str(last_msg.id),
            "sender_id": str(last_msg.sender.id),
            "message_type": last_msg.message_type,
            "content": last_msg.content,
            "created_at": last_msg.created_at,
            "is_read": last_msg.is_read,
        }


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.full_name', read_only=True)
    sender_role = serializers.CharField(source='sender.role', read_only=True)

    class Meta:
        model = Message
        fields = [
            'id',
            'conversation',
            'sender',
            'sender_name',
            'sender_role',
            'message_type',
            'content',
            'attachment',
            'is_read',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['sender', 'is_read']


class SendMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = [
            'message_type',
            'content',
            'attachment',
        ]

    def validate_attachment(self, value):
        if value:
            validate_file_extension(value, ['.pdf', '.jpg', '.jpeg', '.png', '.doc', '.docx', '.txt'])
            validate_file_size(value, max_mb=10)
        return value

    def validate(self, attrs):
        message_type = attrs.get('message_type', 'text')
        content = attrs.get('content')
        attachment = attrs.get('attachment')

        if message_type == 'text' and not content:
            raise serializers.ValidationError("Text message must include content.")

        if message_type in ['file', 'image'] and not attachment:
            raise serializers.ValidationError("Attachment is required for file/image messages.")

        return attrs