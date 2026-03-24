from django.db import models
from django.conf import settings
from core.models import TimeStampedUUIDModel
from courses.models import Course
from batches.models import Batch


class Announcement(TimeStampedUUIDModel):
    class AudienceType(models.TextChoices):
        COURSE = "course", "Course"
        BATCH = "batch", "Batch"
        GLOBAL = "global", "Global"

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_announcements'
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    audience_type = models.CharField(
        max_length=20,
        choices=AudienceType.choices
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='announcements',
        blank=True,
        null=True
    )
    batch = models.ForeignKey(
        Batch,
        on_delete=models.CASCADE,
        related_name='announcements',
        blank=True,
        null=True
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class Notification(TimeStampedUUIDModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    announcement = models.ForeignKey(
        Announcement,
        on_delete=models.CASCADE,
        related_name='notifications',
        blank=True,
        null=True
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.full_name} - {self.title}"