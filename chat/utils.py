from .models import Conversation
from batches.utils import trainer_has_student


def can_access_conversation(user, conversation):
    if user.role == 'trainer':
        return conversation.trainer_id == user.id

    if user.role == 'student':
        return conversation.student_id == user.id

    if user.role in ['admin', 'super_admin']:
        return True

    return False


def can_start_direct_conversation(trainer, student):
    if trainer.role != 'trainer':
        return False

    if student.role != 'student':
        return False

    return trainer_has_student(trainer, student)