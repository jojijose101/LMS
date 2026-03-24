from django.db import models
from django.conf import settings
from core.models import TimeStampedUUIDModel


class Conversation(TimeStampedUUIDModel):
    class ConversationType(models.TextChoices):
        DIRECT = "direct", "Direct"
        BATCH = "batch", "Batch"

    conversation_type = models.CharField(
        max_length=20,
        choices=ConversationType.choices,
        default=ConversationType.DIRECT
    )
    trainer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='trainer_conversations'
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_conversations'
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('trainer', 'student', 'conversation_type')

    def __str__(self):
        return f"{self.trainer.full_name} ↔ {self.student.full_name}"


class Message(TimeStampedUUIDModel):
    class MessageType(models.TextChoices):
        TEXT = "text", "Text"
        FILE = "file", "File"
        IMAGE = "image", "Image"
        SYSTEM = "system", "System"

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )
    message_type = models.CharField(
        max_length=20,
        choices=MessageType.choices,
        default=MessageType.TEXT
    )
    content = models.TextField(blank=True, null=True)
    attachment = models.FileField(upload_to='chat_attachments/', blank=True, null=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['sender']),
        ]

    def __str__(self):
        return f"{self.sender.full_name}: {self.message_type}"