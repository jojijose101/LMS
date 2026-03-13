from django.urls import path
from .views import (
    CreateOrGetDirectConversationAPIView,
    MyConversationListAPIView,
    ConversationMessageListAPIView,
    SendMessageAPIView,
    MarkConversationReadAPIView,
)

urlpatterns = [
    path('chat/conversations/create-or-get/', CreateOrGetDirectConversationAPIView.as_view(), name='chat-create-or-get'),
    path('chat/conversations/', MyConversationListAPIView.as_view(), name='chat-my-conversations'),
    path('chat/conversations/<uuid:conversation_id>/messages/', ConversationMessageListAPIView.as_view(), name='chat-conversation-messages'),
    path('chat/conversations/<uuid:conversation_id>/send/', SendMessageAPIView.as_view(), name='chat-send-message'),
    path('chat/conversations/<uuid:conversation_id>/mark-read/', MarkConversationReadAPIView.as_view(), name='chat-mark-read'),
]