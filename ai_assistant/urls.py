from django.urls import path
from .views import (
    AdminCourseAIAgentListCreateAPIView,
    AdminCourseAIAgentRetrieveUpdateAPIView,
    AdminAIDocumentListCreateAPIView,
    AdminAIDocumentRetrieveUpdateAPIView,
    StudentAvailableAgentsAPIView,
    StudentCreateAIConversationAPIView,
    StudentAIConversationListAPIView,
    StudentAskAIApiView,
)

urlpatterns = [
    path('admin/ai-agents/', AdminCourseAIAgentListCreateAPIView.as_view(), name='admin-ai-agent-list-create'),
    path('admin/ai-agents/<uuid:pk>/', AdminCourseAIAgentRetrieveUpdateAPIView.as_view(), name='admin-ai-agent-detail'),

    path('admin/ai-documents/', AdminAIDocumentListCreateAPIView.as_view(), name='admin-ai-document-list-create'),
    path('admin/ai-documents/<uuid:pk>/', AdminAIDocumentRetrieveUpdateAPIView.as_view(), name='admin-ai-document-detail'),

    path('student/ai-agents/', StudentAvailableAgentsAPIView.as_view(), name='student-ai-agents'),
    path('student/ai-conversations/create/', StudentCreateAIConversationAPIView.as_view(), name='student-ai-conversation-create'),
    path('student/ai-conversations/', StudentAIConversationListAPIView.as_view(), name='student-ai-conversation-list'),
    path('student/ai-conversations/<uuid:conversation_id>/ask/', StudentAskAIApiView.as_view(), name='student-ai-ask'),
]