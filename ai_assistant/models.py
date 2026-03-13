from django.db import models
from django.conf import settings
from core.models import TimeStampedUUIDModel
from courses.models import Course


class CourseAIAgent(TimeStampedUUIDModel):
    course = models.OneToOneField(
        Course,
        on_delete=models.CASCADE,
        related_name='ai_agent'
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    provider = models.CharField(max_length=50, default='gemini')
    model_name = models.CharField(max_length=100, default='gemini-1.5-flash')
    system_prompt = models.TextField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.course.title} AI Agent"


class AIDocumentSource(TimeStampedUUIDModel):
    class SourceType(models.TextChoices):
        PDF = 'pdf', 'PDF'
        TEXT = 'text', 'Text'
        NOTE = 'note', 'Note'
        TRANSCRIPT = 'transcript', 'Transcript'

    class ProcessingStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSED = 'processed', 'Processed'
        FAILED = 'failed', 'Failed'

    agent = models.ForeignKey(
        CourseAIAgent,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    title = models.CharField(max_length=255)
    source_type = models.CharField(max_length=30, choices=SourceType.choices)
    file = models.FileField(upload_to='ai_documents/', blank=True, null=True)
    raw_text = models.TextField(blank=True, null=True)
    extracted_text = models.TextField(blank=True, null=True)
    processing_status = models.CharField(
        max_length=20,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.PENDING
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class AIConversation(TimeStampedUUIDModel):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ai_conversations'
    )
    agent = models.ForeignKey(
        CourseAIAgent,
        on_delete=models.CASCADE,
        related_name='conversations'
    )
    title = models.CharField(max_length=255, blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.student.full_name} - {self.agent.name}"


class AIMessage(TimeStampedUUIDModel):
    class Role(models.TextChoices):
        USER = 'user', 'User'
        ASSISTANT = 'assistant', 'Assistant'
        SYSTEM = 'system', 'System'

    conversation = models.ForeignKey(
        AIConversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    role = models.CharField(max_length=20, choices=Role.choices)
    content = models.TextField()
    tokens_used = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.role} - {self.conversation_id}"