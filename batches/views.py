from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Batch, BatchStudent
from .serializers import BatchSerializer, BatchStudentSerializer, TrainerBatchDetailSerializer
from accounts.permissions import IsAdminUserRole, IsTrainerUserRole
from progress.models import LessonProgress
from progress.serializers import LessonProgressSerializer
from accounts.models import User
from .utils import trainer_has_student



class AdminBatchListCreateAPIView(generics.ListCreateAPIView):
    queryset = Batch.objects.select_related('course', 'trainer').all().order_by('-created_at')
    serializer_class = BatchSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminBatchRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Batch.objects.select_related('course', 'trainer').all()
    serializer_class = BatchSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

class AdminBatchStudentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = BatchStudentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = BatchStudent.objects.select_related('batch', 'student').all().order_by('-joined_at')
        batch_id = self.request.query_params.get('batch')
        if batch_id:
            queryset = queryset.filter(batch_id=batch_id)
        return queryset

class AdminBatchStudentRetrieveAPIView(generics.RetrieveAPIView):
    queryset = BatchStudent.objects.select_related('batch', 'student').all()
    serializer_class = BatchStudentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class TrainerMyBatchesAPIView(generics.ListAPIView):
    serializer_class = TrainerBatchDetailSerializer
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get_queryset(self):
        return Batch.objects.filter(
            trainer=self.request.user,
            is_active=True
        ).select_related(
            'course',
            'trainer'
        ).prefetch_related(
            'batch_students__student',
            'course__modules__lessons__resources'
        ).order_by('-created_at')
    
class TrainerMyStudentsAPIView(APIView):
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get(self, request):
        batch_students = BatchStudent.objects.filter(
            batch__trainer=request.user,
            batch__is_active=True
        ).select_related(
            'student',
            'batch',
            'batch__course'
        ).order_by('student__full_name')

        data = []
        seen_students = set()

        for item in batch_students:
            if item.student.id in seen_students:
                continue
            seen_students.add(item.student.id)

            data.append({
                "student_id": str(item.student.id),
                "full_name": item.student.full_name,
                "email": item.student.email,
                "phone": item.student.phone,
                "is_active": item.student.is_active,
                "is_blocked": item.student.is_blocked,
                "batch_id": str(item.batch.id),
                "batch_name": item.batch.name,
                "course_id": str(item.batch.course.id),
                "course_title": item.batch.course.title,
            })

        return Response(data)

class TrainerStudentProgressAPIView(APIView):
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get(self, request, student_id):
        try:
            student = User.objects.get(id=student_id, role='student')
        except User.DoesNotExist:
            return Response({"detail": "Student not found."}, status=status.HTTP_404_NOT_FOUND)

        if not trainer_has_student(request.user, student):
            return Response({"detail": "You are not allowed to view this student."}, status=status.HTTP_403_FORBIDDEN)

        progress_records = LessonProgress.objects.filter(
            student=student
        ).select_related(
            'lesson',
            'lesson__module',
            'lesson__module__course'
        ).order_by('-updated_at')

        return Response({
            "student": {
                "id": str(student.id),
                "full_name": student.full_name,
                "email": student.email,
                "phone": student.phone,
            },
            "progress": LessonProgressSerializer(progress_records, many=True).data
        })