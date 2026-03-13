from django.utils import timezone
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import LiveClass, LiveClassAttendance
from .serializers import LiveClassSerializer, LiveClassAttendanceSerializer
from .utils import can_student_access_live_class, can_trainer_manage_live_class, get_live_class_status
from accounts.permissions import IsAdminUserRole, IsTrainerUserRole, IsStudentUserRole
from batches.models import BatchStudent


class AdminLiveClassListCreateAPIView(generics.ListCreateAPIView):
    queryset = LiveClass.objects.select_related(
        'created_by', 'trainer', 'course', 'batch'
    ).all().order_by('start_time')
    serializer_class = LiveClassSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class AdminLiveClassRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = LiveClass.objects.select_related(
        'created_by', 'trainer', 'course', 'batch'
    ).all()
    serializer_class = LiveClassSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class TrainerLiveClassListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = LiveClassSerializer
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get_queryset(self):
        return LiveClass.objects.filter(
            trainer=self.request.user,
            is_active=True
        ).select_related(
            'created_by', 'trainer', 'course', 'batch'
        ).order_by('start_time')

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        trainer = serializer.validated_data.get('trainer')
        batch = serializer.validated_data.get('batch')

        if trainer.id != request.user.id:
            return Response(
                {"detail": "You can only create live classes for yourself."},
                status=status.HTTP_403_FORBIDDEN
            )

        if batch and batch.trainer_id != request.user.id:
            return Response(
                {"detail": "You can only create live classes for your own batch."},
                status=status.HTTP_403_FORBIDDEN
            )

        live_class = serializer.save(created_by=request.user)
        return Response(LiveClassSerializer(live_class).data, status=status.HTTP_201_CREATED)
    
class StudentLiveClassListAPIView(generics.ListAPIView):
    serializer_class = LiveClassSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        live_classes = LiveClass.objects.filter(
            is_active=True,
            course__is_published=True,
            course__status='published'
        ).select_related(
            'created_by', 'trainer', 'course', 'batch'
        ).order_by('start_time')

        allowed_ids = []
        for item in live_classes:
            if can_student_access_live_class(self.request.user, item):
                allowed_ids.append(item.id)

        return LiveClass.objects.filter(id__in=allowed_ids).select_related(
            'created_by', 'trainer', 'course', 'batch'
        ).order_by('start_time')
    

class StudentLiveClassDetailAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get(self, request, live_class_id):
        try:
            live_class = LiveClass.objects.select_related(
                'created_by', 'trainer', 'course', 'batch'
            ).get(id=live_class_id, is_active=True)
        except LiveClass.DoesNotExist:
            return Response({"detail": "Live class not found."}, status=status.HTTP_404_NOT_FOUND)

        if not can_student_access_live_class(request.user, live_class):
            return Response({"detail": "You do not have access to this live class."}, status=status.HTTP_403_FORBIDDEN)

        data = LiveClassSerializer(live_class).data
        data["computed_status"] = get_live_class_status(live_class)
        return Response(data)


class StudentJoinLiveClassAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def post(self, request, live_class_id):
        try:
            live_class = LiveClass.objects.select_related('course', 'batch').get(id=live_class_id, is_active=True)
        except LiveClass.DoesNotExist:
            return Response({"detail": "Live class not found."}, status=status.HTTP_404_NOT_FOUND)

        if not can_student_access_live_class(request.user, live_class):
            return Response({"detail": "You do not have access to this live class."}, status=status.HTTP_403_FORBIDDEN)

        attendance, created = LiveClassAttendance.objects.get_or_create(
            live_class=live_class,
            student=request.user,
            defaults={
                'status': 'attended',
                'joined_at': timezone.now()
            }
        )

        if not created and attendance.status != 'attended':
            attendance.status = 'attended'
            attendance.joined_at = timezone.now()
            attendance.save()

        return Response({
            "detail": "Live class join recorded.",
            "meeting_link": live_class.meeting_link,
            "attendance": LiveClassAttendanceSerializer(attendance).data
        })

class TrainerLiveClassRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = LiveClassSerializer
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get_queryset(self):
        return LiveClass.objects.filter(
            trainer=self.request.user
        ).select_related(
            'created_by', 'trainer', 'course', 'batch'
        )
    

class TrainerLiveClassAttendanceAPIView(generics.ListAPIView):
    serializer_class = LiveClassAttendanceSerializer
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get_queryset(self):
        live_class_id = self.kwargs['live_class_id']
        return LiveClassAttendance.objects.filter(
            live_class_id=live_class_id,
            live_class__trainer=self.request.user
        ).select_related(
            'student',
            'live_class'
        ).order_by('-joined_at')

class AdminLiveClassAttendanceAPIView(generics.ListAPIView):
    serializer_class = LiveClassAttendanceSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        live_class_id = self.kwargs['live_class_id']
        return LiveClassAttendance.objects.filter(
            live_class_id=live_class_id
        ).select_related(
            'student',
            'live_class'
        ).order_by('-joined_at')