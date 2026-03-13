from courses.utils import can_student_access_lesson
from batches.utils import trainer_has_student


def can_student_submit_assignment(user, assignment):
    lesson = assignment.lesson
    return can_student_access_lesson(user, lesson)


def can_trainer_review_submission(trainer, submission):
    return trainer_has_student(trainer, submission.student)