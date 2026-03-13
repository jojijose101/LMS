from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework import generics
from .models import LessonProgress
from .serializers import LessonProgressSerializer
from accounts.permissions import IsStudentUserRole
from courses.models import Lesson
from courses.utils import can_student_access_lesson


class StudentLessonProgressUpsertAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def post(self, request):
        lesson_id = request.data.get('lesson')

        if not lesson_id:
            return Response({"detail": "lesson is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            lesson = Lesson.objects.select_related('module', 'module__course').get(id=lesson_id)
        except Lesson.DoesNotExist:
            return Response({"detail": "Lesson not found."}, status=status.HTTP_404_NOT_FOUND)

        if not can_student_access_lesson(request.user, lesson):
            return Response({"detail": "You do not have access to this lesson."}, status=status.HTTP_403_FORBIDDEN)

        watch_percentage = request.data.get('watch_percentage', 0)
        last_position_seconds = request.data.get('last_position_seconds', 0)
        is_completed = request.data.get('is_completed', False)

        progress, created = LessonProgress.objects.get_or_create(
            student=request.user,
            lesson=lesson,
            defaults={
                'watch_percentage': watch_percentage,
                'last_position_seconds': last_position_seconds,
                'is_completed': is_completed,
                'completed_at': timezone.now() if is_completed else None,
            }
        )

        if not created:
            progress.watch_percentage = watch_percentage
            progress.last_position_seconds = last_position_seconds
            progress.is_completed = is_completed
            if is_completed and not progress.completed_at:
                progress.completed_at = timezone.now()
            progress.save()

        return Response(LessonProgressSerializer(progress).data, status=status.HTTP_200_OK)
    
    

class StudentLessonProgressListAPIView(generics.ListAPIView):
    serializer_class = LessonProgressSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        course_id = self.request.query_params.get("course")

        queryset = LessonProgress.objects.filter(
            student=self.request.user
        ).select_related(
            'lesson',
            'lesson__module',
            'lesson__module__course'
        ).order_by('-updated_at')

        if course_id:
            queryset = queryset.filter(lesson__module__course_id=course_id)

        return queryset