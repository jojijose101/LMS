from django.urls import path
from .views import (
    AdminQuizListCreateAPIView,
    AdminQuizRetrieveUpdateAPIView,
    AdminQuizQuestionListCreateAPIView,
    AdminQuizQuestionRetrieveUpdateAPIView,
    AdminQuizOptionListCreateAPIView,
    AdminQuizOptionRetrieveUpdateAPIView,
    StudentQuizListAPIView,
    StudentQuizDetailAPIView,
    StudentStartQuizAttemptAPIView,
    StudentSubmitQuizAttemptAPIView,
    StudentQuizAttemptListAPIView,
    StudentQuizAttemptDetailAPIView,
    TrainerQuizAttemptListAPIView,
    AdminQuizAttemptListAPIView,
)

urlpatterns = [
    path('admin/quizzes/', AdminQuizListCreateAPIView.as_view(), name='admin-quiz-list-create'),
    path('admin/quizzes/<uuid:pk>/', AdminQuizRetrieveUpdateAPIView.as_view(), name='admin-quiz-detail'),

    path('admin/quiz-questions/', AdminQuizQuestionListCreateAPIView.as_view(), name='admin-quiz-question-list-create'),
    path('admin/quiz-questions/<uuid:pk>/', AdminQuizQuestionRetrieveUpdateAPIView.as_view(), name='admin-quiz-question-detail'),

    path('admin/quiz-options/', AdminQuizOptionListCreateAPIView.as_view(), name='admin-quiz-option-list-create'),
    path('admin/quiz-options/<uuid:pk>/', AdminQuizOptionRetrieveUpdateAPIView.as_view(), name='admin-quiz-option-detail'),

    path('student/quizzes/', StudentQuizListAPIView.as_view(), name='student-quiz-list'),
    path('student/quizzes/<uuid:quiz_id>/', StudentQuizDetailAPIView.as_view(), name='student-quiz-detail'),
    path('student/quiz-attempts/start/', StudentStartQuizAttemptAPIView.as_view(), name='student-quiz-attempt-start'),
    path('student/quiz-attempts/<uuid:attempt_id>/submit/', StudentSubmitQuizAttemptAPIView.as_view(), name='student-quiz-attempt-submit'),
    path('student/quiz-attempts/', StudentQuizAttemptListAPIView.as_view(), name='student-quiz-attempt-list'),
    path('student/quiz-attempts/<uuid:attempt_id>/', StudentQuizAttemptDetailAPIView.as_view(), name='student-quiz-attempt-detail'),

    path('trainer/quiz-attempts/', TrainerQuizAttemptListAPIView.as_view(), name='trainer-quiz-attempt-list'),
    path('admin/quiz-attempts/', AdminQuizAttemptListAPIView.as_view(), name='admin-quiz-attempt-list'),
]

