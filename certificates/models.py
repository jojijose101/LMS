from django.db import models
from django.conf import settings
from core.models import TimeStampedUUIDModel
from courses.models import Course


class Certificate(TimeStampedUUIDModel):
    class Status(models.TextChoices):
        ISSUED = 'issued', 'Issued'
        REVOKED = 'revoked', 'Revoked'

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='certificates'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='certificates'
    )
    certificate_number = models.CharField(max_length=100, unique=True)
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='issued_certificates'
    )
    issue_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ISSUED
    )
    file = models.FileField(upload_to='certificates/', blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('student', 'course')

    def __str__(self):
        return f"{self.student.full_name} - {self.course.title}"