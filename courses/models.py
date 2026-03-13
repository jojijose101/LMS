from django.db import models
from django.conf import settings
from core.models import TimeStampedUUIDModel


class Course(TimeStampedUUIDModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        ARCHIVED = "archived", "Archived"

    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)
    thumbnail = models.ImageField(upload_to='course_thumbnails/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    is_published = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_courses'
    )

    def __str__(self):
        return self.title


class Module(TimeStampedUUIDModel):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    order = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        unique_together = ('course', 'order')

    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Lesson(TimeStampedUUIDModel):
    class LessonType(models.TextChoices):
        VIDEO = "video", "Video"
        PDF = "pdf", "PDF"
        ASSIGNMENT = "assignment", "Assignment"
        TEXT = "text", "Text"
        MIXED = "mixed", "Mixed"

    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    lesson_type = models.CharField(max_length=20, choices=LessonType.choices)
    description = models.TextField(blank=True, null=True)
    order = models.PositiveIntegerField()
    is_preview = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    duration_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
        unique_together = ('module', 'order')

    def __str__(self):
        return self.title


class LessonVideo(TimeStampedUUIDModel):
    lesson = models.OneToOneField(Lesson, on_delete=models.CASCADE, related_name='video')
    video_file = models.FileField(upload_to='lesson_videos/')
    streaming_url = models.URLField(blank=True, null=True)
    duration_seconds = models.PositiveIntegerField(default=0)
    is_downloadable = models.BooleanField(default=False)

    def __str__(self):
        return f"Video - {self.lesson.title}"


class LessonResource(TimeStampedUUIDModel):
    class ResourceType(models.TextChoices):
        PDF_NOTE = "pdf_note", "PDF Note"
        QUESTION_PDF = "question_pdf", "Question PDF"
        ASSIGNMENT_PDF = "assignment_pdf", "Assignment PDF"
        ATTACHMENT = "attachment", "Attachment"

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='resources')
    title = models.CharField(max_length=255)
    resource_type = models.CharField(max_length=30, choices=ResourceType.choices)
    file = models.FileField(upload_to='lesson_resources/')
    is_downloadable = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.lesson.title} - {self.title}"