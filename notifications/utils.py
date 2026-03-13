from accounts.models import User
from enrollments.models import Enrollment
from batches.models import BatchStudent
from .models import Notification


def create_notifications_for_announcement(announcement):
    recipients = []

    if announcement.audience_type == 'global':
        recipients = User.objects.filter(
            is_active=True
        ).exclude(
            is_blocked=True
        )

    elif announcement.audience_type == 'course':
        enrollments = Enrollment.objects.filter(
            course=announcement.course,
            status='active'
        ).select_related('student')

        recipients = [enrollment.student for enrollment in enrollments if enrollment.student.is_active and not enrollment.student.is_blocked]

    elif announcement.audience_type == 'batch':
        batch_students = BatchStudent.objects.filter(
            batch=announcement.batch
        ).select_related('student')

        recipients = [item.student for item in batch_students if item.student.is_active and not item.student.is_blocked]

        trainer = announcement.batch.trainer
        if trainer.is_active and not trainer.is_blocked:
            recipients.append(trainer)

    created_ids = set()
    notifications = []

    for user in recipients:
        if str(user.id) in created_ids:
            continue
        created_ids.add(str(user.id))

        notifications.append(
            Notification(
                user=user,
                announcement=announcement,
                title=announcement.title,
                message=announcement.message
            )
        )

    Notification.objects.bulk_create(notifications)