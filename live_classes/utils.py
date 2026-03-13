from django.utils import timezone
from enrollments.utils import has_active_enrollment
from batches.utils import trainer_has_student
from batches.models import BatchStudent


def can_student_access_live_class(student, live_class):
    if student.role != 'student' or not student.is_active or student.is_blocked:
        return False

    if not has_active_enrollment(student, live_class.course):
        return False

    if live_class.batch:
        return BatchStudent.objects.filter(
            batch=live_class.batch,
            student=student
        ).exists()

    return True


def can_trainer_manage_live_class(trainer, live_class):
    return trainer.role == 'trainer' and live_class.trainer_id == trainer.id


def get_live_class_status(live_class):
    now = timezone.now()

    if live_class.status == 'cancelled':
        return 'cancelled'

    if live_class.start_time <= now <= live_class.end_time:
        return 'live'

    if now > live_class.end_time:
        return 'completed'

    return 'scheduled'