from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.models import User
from accounts.permissions import IsAdminUserRole, IsTrainerUserRole, IsStudentUserRole
from courses.models import Course
from enrollments.models import Enrollment
from batches.models import Batch, BatchStudent
from progress.models import LessonProgress
from .serializers import (
    AdminDashboardSerializer,
    TrainerDashboardSerializer,
    StudentDashboardSerializer,
)
from django.core.cache import cache


class AdminDashboardAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get(self, request):
        cache_key = f"admin_dashboard_{request.user.id}"
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)

        today = timezone.now().date()

        total_students = User.objects.filter(role='student').count()
        total_trainers = User.objects.filter(role='trainer').count()
        total_courses = Course.objects.count()
        total_published_courses = Course.objects.filter(
            is_published=True,
            status='published'
        ).count()
        total_active_enrollments = Enrollment.objects.filter(
            status='active',
            access_start__lte=today,
            access_end__gte=today
        ).count()
        total_batches = Batch.objects.filter(is_active=True).count()
        blocked_students = User.objects.filter(role='student', is_blocked=True).count()

        recent_students_qs = User.objects.filter(role='student').order_by('-created_at')[:5]
        recent_students = [
            {
                "id": str(student.id),
                "full_name": student.full_name,
                "email": student.email,
                "phone": student.phone,
                "is_active": student.is_active,
                "is_blocked": student.is_blocked,
                "created_at": student.created_at,
            }
            for student in recent_students_qs
        ]

        recent_enrollments_qs = Enrollment.objects.select_related(
            'student', 'course', 'enrolled_by'
        ).order_by('-created_at')[:5]

        recent_enrollments = [
            {
                "id": str(enrollment.id),
                "student_name": enrollment.student.full_name,
                "course_title": enrollment.course.title,
                "status": enrollment.status,
                "access_start": enrollment.access_start,
                "access_end": enrollment.access_end,
                "enrolled_by": enrollment.enrolled_by.full_name if enrollment.enrolled_by else None,
                "created_at": enrollment.created_at,
            }
            for enrollment in recent_enrollments_qs
        ]

        data = {
            "total_students": total_students,
            "total_trainers": total_trainers,
            "total_courses": total_courses,
            "total_published_courses": total_published_courses,
            "total_active_enrollments": total_active_enrollments,
            "total_batches": total_batches,
            "blocked_students": blocked_students,
            "recent_students": recent_students,
            "recent_enrollments": recent_enrollments,
        }

        cache.set(cache_key, data, timeout=300)
        return Response(data)
    

class TrainerDashboardAPIView(APIView):
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get(self, request):
        trainer = request.user

        batches_qs = Batch.objects.filter(
            trainer=trainer,
            is_active=True
        ).select_related('course').prefetch_related('batch_students__student')

        total_batches = batches_qs.count()

        batch_students_qs = BatchStudent.objects.filter(
            batch__trainer=trainer,
            batch__is_active=True
        ).select_related(
            'student',
            'batch',
            'batch__course'
        )

        student_map = {}
        for item in batch_students_qs:
            student_map[str(item.student.id)] = item.student

        total_students = len(student_map)
        total_active_students = len([
            s for s in student_map.values()
            if s.is_active and not s.is_blocked
        ])

        batches = []
        for batch in batches_qs:
            batches.append({
                "id": str(batch.id),
                "name": batch.name,
                "course_id": str(batch.course.id),
                "course_title": batch.course.title,
                "start_date": batch.start_date,
                "end_date": batch.end_date,
                "student_count": batch.batch_students.count(),
            })

        progress_qs = LessonProgress.objects.filter(
            student__student_batches__batch__trainer=trainer,
            student__student_batches__batch__is_active=True
        ).select_related(
            'student',
            'lesson',
            'lesson__module',
            'lesson__module__course'
        ).order_by('-updated_at')[:10].distinct()

        recent_progress = [
            {
                "id": str(progress.id),
                "student_id": str(progress.student.id),
                "student_name": progress.student.full_name,
                "lesson_title": progress.lesson.title,
                "module_title": progress.lesson.module.title,
                "course_title": progress.lesson.module.course.title,
                "watch_percentage": str(progress.watch_percentage),
                "is_completed": progress.is_completed,
                "updated_at": progress.updated_at,
            }
            for progress in progress_qs
        ]

        data = {
            "total_batches": total_batches,
            "total_students": total_students,
            "total_active_students": total_active_students,
            "batches": batches,
            "recent_progress": recent_progress,
        }

        serializer = TrainerDashboardSerializer(data)
        return Response(serializer.data)
    


class StudentDashboardAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get(self, request):
        today = timezone.now().date()
        student = request.user

        active_enrollments_qs = Enrollment.objects.filter(
            student=student,
            status='active',
            access_start__lte=today,
            access_end__gte=today,
            course__is_published=True,
            course__status='published'
        ).select_related('course').order_by('access_end')

        total_active_courses = active_enrollments_qs.count()

        completed_lessons_qs = LessonProgress.objects.filter(
            student=student,
            is_completed=True
        )
        total_completed_lessons = completed_lessons_qs.count()

        in_progress_lessons_qs = LessonProgress.objects.filter(
            student=student,
            is_completed=False,
            watch_percentage__gt=0
        )
        total_in_progress_lessons = in_progress_lessons_qs.count()

        recent_progress_qs = LessonProgress.objects.filter(
            student=student
        ).select_related(
            'lesson',
            'lesson__module',
            'lesson__module__course'
        ).order_by('-updated_at')[:10]

        recent_progress = [
            {
                "id": str(progress.id),
                "lesson_title": progress.lesson.title,
                "module_title": progress.lesson.module.title,
                "course_title": progress.lesson.module.course.title,
                "watch_percentage": str(progress.watch_percentage),
                "is_completed": progress.is_completed,
                "updated_at": progress.updated_at,
            }
            for progress in recent_progress_qs
        ]

        expiring_courses = [
            {
                "enrollment_id": str(enrollment.id),
                "course_id": str(enrollment.course.id),
                "course_title": enrollment.course.title,
                "access_end": enrollment.access_end,
                "days_left": (enrollment.access_end - today).days,
            }
            for enrollment in active_enrollments_qs[:5]
        ]

        data = {
            "total_active_courses": total_active_courses,
            "total_completed_lessons": total_completed_lessons,
            "total_in_progress_lessons": total_in_progress_lessons,
            "recent_progress": recent_progress,
            "expiring_courses": expiring_courses,
        }

        serializer = StudentDashboardSerializer(data)
        return Response(serializer.data)
    

class TrainerStudentSummaryAPIView(APIView):
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get(self, request):
        trainer = request.user

        batch_students_qs = BatchStudent.objects.filter(
            batch__trainer=trainer,
            batch__is_active=True
        ).select_related(
            'student',
            'batch',
            'batch__course'
        ).order_by('student__full_name')

        seen = set()
        students = []

        for item in batch_students_qs:
            if item.student.id in seen:
                continue
            seen.add(item.student.id)

            completed_count = LessonProgress.objects.filter(
                student=item.student,
                is_completed=True
            ).count()

            total_progress_count = LessonProgress.objects.filter(
                student=item.student
            ).count()

            students.append({
                "student_id": str(item.student.id),
                "full_name": item.student.full_name,
                "email": item.student.email,
                "phone": item.student.phone,
                "batch_name": item.batch.name,
                "course_title": item.batch.course.title,
                "completed_lessons": completed_count,
                "progress_records": total_progress_count,
                "is_active": item.student.is_active,
                "is_blocked": item.student.is_blocked,
            })

        return Response(students)



class StudentCourseProgressSummaryAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get(self, request):
        student = request.user
        today = timezone.now().date()

        enrollments = Enrollment.objects.filter(
            student=student,
            status='active',
            access_start__lte=today,
            access_end__gte=today
        ).select_related('course')

        result = []

        for enrollment in enrollments:
            course = enrollment.course

            total_lessons = 0
            completed_lessons = 0

            for module in course.modules.filter(is_active=True):
                lessons = module.lessons.filter(is_active=True)
                total_lessons += lessons.count()

                completed_lessons += LessonProgress.objects.filter(
                    student=student,
                    lesson__in=lessons,
                    is_completed=True
                ).count()

            completion_percentage = 0
            if total_lessons > 0:
                completion_percentage = round((completed_lessons / total_lessons) * 100, 2)

            result.append({
                "course_id": str(course.id),
                "course_title": course.title,
                "total_lessons": total_lessons,
                "completed_lessons": completed_lessons,
                "completion_percentage": completion_percentage,
                "access_end": enrollment.access_end,
            })

        return Response(result)
    
