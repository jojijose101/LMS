from .models import BatchStudent


def trainer_has_student(trainer, student):
    return BatchStudent.objects.filter(
        batch__trainer=trainer,
        batch__is_active=True,
        student=student
    ).exists()