from django.utils import timezone
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Assignment, AssignmentSubmission
from .serializers import (
    AssignmentSerializer,
    AssignmentSubmissionSerializer,
    AssignmentSubmissionCreateSerializer,
    AssignmentSubmissionReviewSerializer,
)
from .utils import can_student_submit_assignment, can_trainer_review_submission
from accounts.permissions import IsAdminUserRole, IsStudentUserRole, IsTrainerUserRole





class AdminAssignmentListCreateAPIView(generics.ListCreateAPIView):
    queryset = Assignment.objects.select_related(
        'lesson',
        'lesson__module',
        'lesson__module__course'
    ).all().order_by('-created_at')
    serializer_class = AssignmentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminAssignmentRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Assignment.objects.select_related(
        'lesson',
        'lesson__module',
        'lesson__module__course'
    ).all()
    serializer_class = AssignmentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

class StudentAssignmentListAPIView(generics.ListAPIView):
    serializer_class = AssignmentSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        assignments = Assignment.objects.select_related(
            'lesson',
            'lesson__module',
            'lesson__module__course'
        ).filter(
            is_active=True,
            lesson__is_active=True,
            lesson__module__is_active=True
        ).order_by('-created_at')

        allowed_ids = []
        for assignment in assignments:
            if can_student_submit_assignment(self.request.user, assignment):
                allowed_ids.append(assignment.id)

        return Assignment.objects.filter(id__in=allowed_ids).select_related(
            'lesson',
            'lesson__module',
            'lesson__module__course'
        )

class StudentAssignmentSubmissionCreateAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def post(self, request):
        serializer = AssignmentSubmissionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        assignment = serializer.validated_data['assignment']

        if not can_student_submit_assignment(request.user, assignment):
            return Response(
                {"detail": "You do not have access to this assignment."},
                status=status.HTTP_403_FORBIDDEN
            )

        submission, created = AssignmentSubmission.objects.get_or_create(
            assignment=assignment,
            student=request.user,
            defaults={
                'submitted_file': serializer.validated_data.get('submitted_file'),
                'submitted_text': serializer.validated_data.get('submitted_text'),
                'status': 'submitted',
            }
        )

        if not created:
            submission.submitted_file = serializer.validated_data.get('submitted_file')
            submission.submitted_text = serializer.validated_data.get('submitted_text')
            submission.status = 'submitted'
            submission.marks_awarded = None
            submission.feedback = ''
            submission.reviewed_by = None
            submission.reviewed_at = None
            submission.save()

        return Response(
            AssignmentSubmissionSerializer(submission).data,
            status=status.HTTP_200_OK
        )
    
class StudentMySubmissionListAPIView(generics.ListAPIView):
    serializer_class = AssignmentSubmissionSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        queryset = AssignmentSubmission.objects.filter(
            student=self.request.user
        ).select_related(
            'assignment',
            'assignment__lesson',
            'assignment__lesson__module',
            'assignment__lesson__module__course',
            'reviewed_by'
        ).order_by('-updated_at')

        assignment_id = self.request.query_params.get('assignment')
        if assignment_id:
            queryset = queryset.filter(assignment_id=assignment_id)

        return queryset

class TrainerSubmissionListAPIView(generics.ListAPIView):
    serializer_class = AssignmentSubmissionSerializer
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get_queryset(self):
        queryset = AssignmentSubmission.objects.filter(
            student__student_batches__batch__trainer=self.request.user,
            student__student_batches__batch__is_active=True
        ).select_related(
            'assignment',
            'assignment__lesson',
            'assignment__lesson__module',
            'assignment__lesson__module__course',
            'student',
            'reviewed_by'
        ).order_by('-updated_at').distinct()

        assignment_id = self.request.query_params.get('assignment')
        student_id = self.request.query_params.get('student')
        status_param = self.request.query_params.get('status')

        if assignment_id:
            queryset = queryset.filter(assignment_id=assignment_id)
        if student_id:
            queryset = queryset.filter(student_id=student_id)
        if status_param:
            queryset = queryset.filter(status=status_param)

        return queryset


class TrainerReviewSubmissionAPIView(APIView):
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def patch(self, request, submission_id):
        try:
            submission = AssignmentSubmission.objects.select_related(
                'student',
                'assignment'
            ).get(id=submission_id)
        except AssignmentSubmission.DoesNotExist:
            return Response({"detail": "Submission not found."}, status=status.HTTP_404_NOT_FOUND)

        if not can_trainer_review_submission(request.user, submission):
            return Response(
                {"detail": "You are not allowed to review this submission."},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = AssignmentSubmissionReviewSerializer(submission, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        submission = serializer.save(
            reviewed_by=request.user,
            reviewed_at=timezone.now()
        )

        return Response(AssignmentSubmissionSerializer(submission).data)
    
class AdminSubmissionListAPIView(generics.ListAPIView):
    serializer_class = AssignmentSubmissionSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = AssignmentSubmission.objects.select_related(
            'assignment',
            'assignment__lesson',
            'assignment__lesson__module',
            'assignment__lesson__module__course',
            'student',
            'reviewed_by'
        ).order_by('-updated_at')

        assignment_id = self.request.query_params.get('assignment')
        student_id = self.request.query_params.get('student')
        status_param = self.request.query_params.get('status')

        if assignment_id:
            queryset = queryset.filter(assignment_id=assignment_id)
        if student_id:
            queryset = queryset.filter(student_id=student_id)
        if status_param:
            queryset = queryset.filter(status=status_param)

        return queryset


class AdminReviewSubmissionAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def patch(self, request, submission_id):
        try:
            submission = AssignmentSubmission.objects.get(id=submission_id)
        except AssignmentSubmission.DoesNotExist:
            return Response({"detail": "Submission not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = AssignmentSubmissionReviewSerializer(submission, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        submission = serializer.save(
            reviewed_by=request.user,
            reviewed_at=timezone.now()
        )

        return Response(AssignmentSubmissionSerializer(submission).data)