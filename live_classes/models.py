from django.db import models
from django.conf import settings
from core.models import TimeStampedUUIDModel
from courses.models import Course
from batches.models import Batch


class LiveClass(TimeStampedUUIDModel):
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', 'Scheduled'
        LIVE = 'live', 'Live'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_live_classes'
    )
    trainer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='hosted_live_classes'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='live_classes'
    )
    batch = models.ForeignKey(
        Batch,
        on_delete=models.CASCADE,
        related_name='live_classes',
        blank=True,
        null=True
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    meeting_link = models.URLField()
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class LiveClassAttendance(TimeStampedUUIDModel):
    class AttendanceStatus(models.TextChoices):
        REGISTERED = 'registered', 'Registered'
        ATTENDED = 'attended', 'Attended'
        MISSED = 'missed', 'Missed'

    live_class = models.ForeignKey(
        LiveClass,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='live_class_attendance'
    )
    status = models.CharField(
        max_length=20,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.REGISTERED
    )
    joined_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ('live_class', 'student')

    def __str__(self):
        return f"{self.student.full_name} - {self.live_class.title}"