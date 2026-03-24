from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer, SendMessageSerializer
from .utils import can_access_conversation, can_start_direct_conversation
from accounts.permissions import IsTrainerUserRole, IsStudentUserRole, IsAdminUserRole
from accounts.models import User
from batches.utils import trainer_has_student
from core.throttles import ChatRateThrottle



class CreateOrGetDirectConversationAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        trainer_id = request.data.get("trainer")
        student_id = request.data.get("student")

        if not trainer_id or not student_id:
            return Response(
                {"detail": "trainer and student are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            trainer = User.objects.get(id=trainer_id, role='trainer')
            student = User.objects.get(id=student_id, role='student')
        except User.DoesNotExist:
            return Response({"detail": "Trainer or student not found."}, status=status.HTTP_404_NOT_FOUND)

        # Trainer can only create chat for assigned student
        if request.user.role == 'trainer':
            if request.user.id != trainer.id:
                return Response({"detail": "You can only create your own conversations."}, status=status.HTTP_403_FORBIDDEN)

            if not can_start_direct_conversation(trainer, student):
                return Response({"detail": "This trainer is not assigned to this student."}, status=status.HTTP_403_FORBIDDEN)

        # Student can only create chat with trainer assigned through batch
        elif request.user.role == 'student':
            if request.user.id != student.id:
                return Response({"detail": "You can only create your own conversations."}, status=status.HTTP_403_FORBIDDEN)

            if not trainer_has_student(trainer, student):
                return Response({"detail": "This trainer is not assigned to you."}, status=status.HTTP_403_FORBIDDEN)

        # Admin can create conversation
        elif request.user.role not in ['admin', 'super_admin']:
            return Response({"detail": "Not allowed."}, status=status.HTTP_403_FORBIDDEN)

        conversation, created = Conversation.objects.get_or_create(
            trainer=trainer,
            student=student,
            conversation_type='direct',
            defaults={'is_active': True}
        )

        return Response(
            {
                "created": created,
                "conversation": ConversationSerializer(conversation).data
            },
            status=status.HTTP_200_OK
        )


class MyConversationListAPIView(generics.ListAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == 'trainer':
            return Conversation.objects.filter(
                trainer=user,
                is_active=True
            ).select_related('trainer', 'student').prefetch_related('messages').order_by('-updated_at')

        if user.role == 'student':
            return Conversation.objects.filter(
                student=user,
                is_active=True
            ).select_related('trainer', 'student').prefetch_related('messages').order_by('-updated_at')

        if user.role in ['admin', 'super_admin']:
            return Conversation.objects.select_related('trainer', 'student').prefetch_related('messages').order_by('-updated_at')

        return Conversation.objects.none()



class ConversationMessageListAPIView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        conversation_id = self.kwargs['conversation_id']

        try:
            conversation = Conversation.objects.get(id=conversation_id, is_active=True)
        except Conversation.DoesNotExist:
            return Message.objects.none()

        if not can_access_conversation(self.request.user, conversation):
            return Message.objects.none()

        return Message.objects.filter(
            conversation=conversation
        ).select_related(
            'sender'
        ).order_by('created_at')
    

class SendMessageAPIView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [ChatRateThrottle]

    def post(self, request, conversation_id):
        try:
            conversation = Conversation.objects.get(id=conversation_id, is_active=True)
        except Conversation.DoesNotExist:
            return Response({"detail": "Conversation not found."}, status=status.HTTP_404_NOT_FOUND)

        if not can_access_conversation(request.user, conversation):
            return Response({"detail": "You do not have access to this conversation."}, status=status.HTTP_403_FORBIDDEN)

        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        message = serializer.save(
            conversation=conversation,
            sender=request.user
        )

        conversation.save(update_fields=['updated_at'])

        return Response(MessageSerializer(message).data, status=status.HTTP_201_CREATED)


class MarkConversationReadAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, conversation_id):
        try:
            conversation = Conversation.objects.get(id=conversation_id, is_active=True)
        except Conversation.DoesNotExist:
            return Response({"detail": "Conversation not found."}, status=status.HTTP_404_NOT_FOUND)

        if not can_access_conversation(request.user, conversation):
            return Response({"detail": "You do not have access to this conversation."}, status=status.HTTP_403_FORBIDDEN)

        Message.objects.filter(
            conversation=conversation
        ).exclude(
            sender=request.user
        ).update(is_read=True)

        return Response({"detail": "Messages marked as read."}, status=status.HTTP_200_OK)