from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Course, Lesson
from .serializers import CourseDetailSerializer, NestedLessonSerializer
from .utils import can_student_access_course, can_student_access_lesson
from accounts.permissions import IsStudentUserRole
from enrollments.models import Enrollment


class StudentMyCoursesAPIView(generics.ListAPIView):
    serializer_class = CourseDetailSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        today = timezone.now().date()

        enrolled_course_ids = Enrollment.objects.filter(
            student=self.request.user,
            status='active',
            access_start__lte=today,
            access_end__gte=today,
            course__is_published=True,
            course__status='published'
        ).values_list('course_id', flat=True)

        return Course.objects.filter(id__in=enrolled_course_ids).prefetch_related(
            'modules__lessons__resources'
        )

class StudentCourseDetailAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get(self, request, course_id):
        try:
            course = Course.objects.prefetch_related(
                'modules__lessons__resources'
            ).get(id=course_id)
        except Course.DoesNotExist:
            return Response({"detail": "Course not found."}, status=status.HTTP_404_NOT_FOUND)

        if not can_student_access_course(request.user, course):
            return Response({"detail": "You do not have access to this course."}, status=status.HTTP_403_FORBIDDEN)

        return Response(CourseDetailSerializer(course).data)


class StudentLessonDetailAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get(self, request, lesson_id):
        try:
            lesson = Lesson.objects.select_related(
                'module',
                'module__course',
                'video'
            ).prefetch_related(
                'resources'
            ).get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({"detail": "Lesson not found."}, status=status.HTTP_404_NOT_FOUND)

        if not lesson.is_active or not lesson.module.is_active:
            return Response({"detail": "This lesson is not available."}, status=status.HTTP_403_FORBIDDEN)

        if not can_student_access_lesson(request.user, lesson):
            return Response({"detail": "You do not have access to this lesson."}, status=status.HTTP_403_FORBIDDEN)

        return Response(NestedLessonSerializer(lesson).data)