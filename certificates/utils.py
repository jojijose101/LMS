from progress.models import LessonProgress
from enrollments.utils import get_active_enrollment
import uuid
from datetime import date


def get_course_total_active_lessons(course):
    total = 0
    for module in course.modules.filter(is_active=True):
        total += module.lessons.filter(is_active=True).count()
    return total


def get_student_completed_lessons_for_course(student, course):
    return LessonProgress.objects.filter(
        student=student,
        lesson__module__course=course,
        lesson__module__is_active=True,
        lesson__is_active=True,
        is_completed=True
    ).count()


def get_course_completion_summary(student, course):
    total_lessons = get_course_total_active_lessons(course)
    completed_lessons = get_student_completed_lessons_for_course(student, course)

    completion_percentage = 0
    if total_lessons > 0:
        completion_percentage = round((completed_lessons / total_lessons) * 100, 2)

    is_completed = total_lessons > 0 and completed_lessons >= total_lessons

    return {
        "course_id": str(course.id),
        "course_title": course.title,
        "total_lessons": total_lessons,
        "completed_lessons": completed_lessons,
        "completion_percentage": completion_percentage,
        "is_completed": is_completed,
    }


def is_student_eligible_for_certificate(student, course):
    enrollment = get_active_enrollment(student, course)
    if not enrollment:
        return False

    summary = get_course_completion_summary(student, course)
    return summary["is_completed"]




def generate_certificate_number(course_id):
    year = date.today().year
    short_uuid = str(uuid.uuid4()).split('-')[0].upper()
    return f"CERT-{year}-{str(course_id)[:8].upper()}-{short_uuid}"