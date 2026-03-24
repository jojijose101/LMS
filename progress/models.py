from django.db import models
from django.conf import settings
from core.models import TimeStampedUUIDModel
from courses.models import Lesson


class LessonProgress(TimeStampedUUIDModel):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='lesson_progress'
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='progress_records'
    )
    watch_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    last_position_seconds = models.PositiveIntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ('student', 'lesson')
        indexes = [
           models.Index(fields=['student', 'is_completed']),
           models.Index(fields=['lesson']),
        ]

    def __str__(self):
        return f"{self.student.full_name} - {self.lesson.title}"