from django.utils import timezone
from .models import Enrollment


def get_active_enrollment(student, course):
    today = timezone.now().date()
    return Enrollment.objects.filter(
        student=student,
        course=course,
        status='active',
        access_start__lte=today,
        access_end__gte=today,
    ).first()


def has_active_enrollment(student, course):
    return get_active_enrollment(student, course) is not None