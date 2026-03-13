from enrollments.utils import has_active_enrollment


def can_student_access_course(user, course):
    if user.role != 'student':
        return False

    if user.is_blocked or not user.is_active:
        return False

    if not course.is_published or course.status != 'published':
        return False

    return has_active_enrollment(user, course)


def can_student_access_lesson(user, lesson):
    course = lesson.module.course

    if lesson.is_preview:
        return True

    return can_student_access_course(user, course)