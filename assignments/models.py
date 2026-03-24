from django.db import models
from django.conf import settings
from core.models import TimeStampedUUIDModel
from courses.models import Lesson


class Assignment(TimeStampedUUIDModel):
    lesson = models.OneToOneField(
        Lesson,
        on_delete=models.CASCADE,
        related_name='assignment'
    )
    title = models.CharField(max_length=255)
    instructions = models.TextField()
    due_date = models.DateTimeField(blank=True, null=True)
    max_marks = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class AssignmentSubmission(TimeStampedUUIDModel):
    class Status(models.TextChoices):
        SUBMITTED = 'submitted', 'Submitted'
        UNDER_REVIEW = 'under_review', 'Under Review'
        REVIEWED = 'reviewed', 'Reviewed'
        RESUBMIT = 'resubmit', 'Resubmit Required'

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name='submissions'
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='assignment_submissions'
    )
    submitted_file = models.FileField(upload_to='assignment_submissions/', blank=True, null=True)
    submitted_text = models.TextField(blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SUBMITTED
    )
    marks_awarded = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    feedback = models.TextField(blank=True, null=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='reviewed_assignment_submissions'
    )
    reviewed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ('assignment', 'student')
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['assignment', 'status']),
        ]

    def __str__(self):
        return f"{self.student.full_name} - {self.assignment.title}"