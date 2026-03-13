from django.db.models import Max, Sum
from courses.utils import can_student_access_lesson
from .models import QuizAttempt


def can_student_access_quiz(student, quiz):
    return can_student_access_lesson(student, quiz.lesson) and quiz.is_active


def get_next_attempt_number(student, quiz):
    last_attempt = QuizAttempt.objects.filter(
        student=student,
        quiz=quiz
    ).aggregate(max_attempt=Max('attempt_number'))

    return (last_attempt['max_attempt'] or 0) + 1


def get_attempt_count(student, quiz):
    return QuizAttempt.objects.filter(
        student=student,
        quiz=quiz
    ).count()


def calculate_quiz_total_marks(quiz):
    total = quiz.questions.aggregate(total=Sum('marks'))['total']
    return total or 0


def evaluate_attempt(attempt):
    total_marks = 0
    scored_marks = 0

    answers = attempt.answers.select_related('question', 'selected_option')

    for answer in answers:
        question_marks = answer.question.marks
        total_marks += question_marks

        if answer.selected_option and answer.selected_option.is_correct:
            answer.is_correct = True
            answer.marks_awarded = question_marks
            scored_marks += question_marks
        else:
            answer.is_correct = False
            answer.marks_awarded = 0

        answer.save(update_fields=['is_correct', 'marks_awarded', 'updated_at'])

    percentage = 0
    if total_marks > 0:
        percentage = round((scored_marks / total_marks) * 100, 2)

    attempt.score = scored_marks
    attempt.total_marks = total_marks
    attempt.percentage = percentage
    attempt.is_passed = percentage >= attempt.quiz.pass_mark
    attempt.save(update_fields=['score', 'total_marks', 'percentage', 'is_passed', 'updated_at'])

    return attempt