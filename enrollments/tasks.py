from celery import shared_task
from django.utils import timezone
from .models import Enrollment


@shared_task
def expire_old_enrollments():
    today = timezone.now().date()

    enrollments = Enrollment.objects.filter(
        status='active',
        access_end__lt=today
    )

    count = 0
    for enrollment in enrollments:
        enrollment.status = 'expired'
        enrollment.save(update_fields=['status', 'updated_at'])
        count += 1

    return f"{count} enrollments expired."