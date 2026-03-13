from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Quiz, QuizQuestion, QuizOption, QuizAttempt, QuizAnswer
from .serializers import (
    QuizAdminSerializer,
    QuizQuestionAdminSerializer,
    QuizOptionAdminSerializer,
    QuizStudentSerializer,
    QuizAttemptSerializer,
    QuizAnswerSerializer,
    StartQuizAttemptSerializer,
    SubmitQuizAttemptSerializer,
)
from .utils import (
    can_student_access_quiz,
    get_next_attempt_number,
    get_attempt_count,
    evaluate_attempt,
)
from accounts.permissions import IsAdminUserRole, IsStudentUserRole, IsTrainerUserRole
from batches.utils import trainer_has_student




class AdminQuizListCreateAPIView(generics.ListCreateAPIView):
    queryset = Quiz.objects.select_related(
        'lesson',
        'lesson__module',
        'lesson__module__course'
    ).prefetch_related(
        'questions__options'
    ).all().order_by('-created_at')
    serializer_class = QuizAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminQuizRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Quiz.objects.select_related(
        'lesson',
        'lesson__module',
        'lesson__module__course'
    ).prefetch_related(
        'questions__options'
    ).all()
    serializer_class = QuizAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminQuizQuestionListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = QuizQuestionAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = QuizQuestion.objects.select_related('quiz').prefetch_related('options').all().order_by('order')
        quiz_id = self.request.query_params.get('quiz')
        if quiz_id:
            queryset = queryset.filter(quiz_id=quiz_id)
        return queryset


class AdminQuizQuestionRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = QuizQuestion.objects.select_related('quiz').prefetch_related('options').all()
    serializer_class = QuizQuestionAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminQuizOptionListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = QuizOptionAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = QuizOption.objects.select_related('question', 'question__quiz').all().order_by('order')
        question_id = self.request.query_params.get('question')
        if question_id:
            queryset = queryset.filter(question_id=question_id)
        return queryset


class AdminQuizOptionRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = QuizOption.objects.select_related('question', 'question__quiz').all()
    serializer_class = QuizOptionAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class StudentQuizListAPIView(generics.ListAPIView):
    serializer_class = QuizStudentSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        quizzes = Quiz.objects.select_related(
            'lesson',
            'lesson__module',
            'lesson__module__course'
        ).prefetch_related(
            'questions__options'
        ).filter(
            is_active=True,
            lesson__is_active=True,
            lesson__module__is_active=True
        )

        allowed_ids = []
        for quiz in quizzes:
            if can_student_access_quiz(self.request.user, quiz):
                allowed_ids.append(quiz.id)

        return Quiz.objects.filter(id__in=allowed_ids).select_related(
            'lesson',
            'lesson__module',
            'lesson__module__course'
        ).prefetch_related(
            'questions__options'
        ).order_by('-created_at')


class StudentQuizDetailAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get(self, request, quiz_id):
        quiz = get_object_or_404(
            Quiz.objects.select_related(
                'lesson',
                'lesson__module',
                'lesson__module__course'
            ).prefetch_related('questions__options'),
            id=quiz_id,
            is_active=True
        )

        if not can_student_access_quiz(request.user, quiz):
            return Response({"detail": "You do not have access to this quiz."}, status=status.HTTP_403_FORBIDDEN)

        return Response(QuizStudentSerializer(quiz).data)


class StudentStartQuizAttemptAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def post(self, request):
        serializer = StartQuizAttemptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        quiz = get_object_or_404(Quiz, id=serializer.validated_data['quiz'], is_active=True)

        if not can_student_access_quiz(request.user, quiz):
            return Response({"detail": "You do not have access to this quiz."}, status=status.HTTP_403_FORBIDDEN)

        attempt_count = get_attempt_count(request.user, quiz)
        if attempt_count >= quiz.max_attempts:
            return Response(
                {"detail": "Maximum attempt limit reached."},
                status=status.HTTP_400_BAD_REQUEST
            )

        attempt = QuizAttempt.objects.create(
            quiz=quiz,
            student=request.user,
            attempt_number=get_next_attempt_number(request.user, quiz),
            status='started'
        )

        return Response(QuizAttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class StudentSubmitQuizAttemptAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def post(self, request, attempt_id):
        attempt = get_object_or_404(
            QuizAttempt.objects.select_related('quiz', 'student'),
            id=attempt_id,
            student=request.user
        )

        if attempt.status != 'started':
            return Response({"detail": "This attempt is already submitted."}, status=status.HTTP_400_BAD_REQUEST)

        serializer = SubmitQuizAttemptSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        quiz = attempt.quiz

        for item in serializer.validated_data['answers']:
            question = get_object_or_404(QuizQuestion, id=item['question'], quiz=quiz)
            selected_option = None

            option_id = item.get('selected_option')
            if option_id:
                selected_option = get_object_or_404(QuizOption, id=option_id, question=question)

            QuizAnswer.objects.update_or_create(
                attempt=attempt,
                question=question,
                defaults={
                    'selected_option': selected_option
                }
            )

        attempt.status = 'submitted'
        attempt.submitted_at = timezone.now()
        attempt.save(update_fields=['status', 'submitted_at', 'updated_at'])

        evaluate_attempt(attempt)

        return Response({
            "attempt": QuizAttemptSerializer(attempt).data,
            "answers": QuizAnswerSerializer(
                attempt.answers.select_related('question', 'selected_option'),
                many=True
            ).data
        })


class StudentQuizAttemptListAPIView(generics.ListAPIView):
    serializer_class = QuizAttemptSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        queryset = QuizAttempt.objects.filter(
            student=self.request.user
        ).select_related('quiz').order_by('-created_at')

        quiz_id = self.request.query_params.get('quiz')
        if quiz_id:
            queryset = queryset.filter(quiz_id=quiz_id)

        return queryset


class StudentQuizAttemptDetailAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get(self, request, attempt_id):
        attempt = get_object_or_404(
            QuizAttempt.objects.select_related('quiz', 'student'),
            id=attempt_id,
            student=request.user
        )

        answers = attempt.answers.select_related('question', 'selected_option').all()

        return Response({
            "attempt": QuizAttemptSerializer(attempt).data,
            "answers": QuizAnswerSerializer(answers, many=True).data
        })


class TrainerQuizAttemptListAPIView(generics.ListAPIView):
    serializer_class = QuizAttemptSerializer
    permission_classes = [IsAuthenticated, IsTrainerUserRole]

    def get_queryset(self):
        queryset = QuizAttempt.objects.filter(
            student__student_batches__batch__trainer=self.request.user,
            student__student_batches__batch__is_active=True
        ).select_related(
            'quiz',
            'student'
        ).order_by('-created_at').distinct()

        quiz_id = self.request.query_params.get('quiz')
        student_id = self.request.query_params.get('student')
        if quiz_id:
            queryset = queryset.filter(quiz_id=quiz_id)
        if student_id:
            queryset = queryset.filter(student_id=student_id)

        return queryset


class AdminQuizAttemptListAPIView(generics.ListAPIView):
    serializer_class = QuizAttemptSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = QuizAttempt.objects.select_related(
            'quiz',
            'student'
        ).order_by('-created_at')

        quiz_id = self.request.query_params.get('quiz')
        student_id = self.request.query_params.get('student')
        if quiz_id:
            queryset = queryset.filter(quiz_id=quiz_id)
        if student_id:
            queryset = queryset.filter(student_id=student_id)

        return queryset