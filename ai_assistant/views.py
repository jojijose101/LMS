from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import CourseAIAgent, AIDocumentSource, AIConversation, AIMessage
from .serializers import (
    CourseAIAgentSerializer,
    AIDocumentSourceSerializer,
    AIConversationSerializer,
    AIMessageSerializer,
)
from .utils import can_student_access_agent, build_agent_context
from .services import GeminiService
from accounts.permissions import IsAdminUserRole, IsStudentUserRole
from core.throttles import AIRateThrottle





class AdminCourseAIAgentListCreateAPIView(generics.ListCreateAPIView):
    queryset = CourseAIAgent.objects.select_related('course').all().order_by('-created_at')
    serializer_class = CourseAIAgentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminCourseAIAgentRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = CourseAIAgent.objects.select_related('course').all()
    serializer_class = CourseAIAgentSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

class AdminAIDocumentListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = AIDocumentSourceSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = AIDocumentSource.objects.select_related('agent', 'agent__course').all().order_by('-created_at')
        agent_id = self.request.query_params.get('agent')
        if agent_id:
            queryset = queryset.filter(agent_id=agent_id)
        return queryset


class AdminAIDocumentRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = AIDocumentSource.objects.select_related('agent', 'agent__course').all()
    serializer_class = AIDocumentSourceSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class StudentCreateAIConversationAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def post(self, request):
        agent_id = request.data.get("agent")

        if not agent_id:
            return Response({"detail": "agent is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            agent = CourseAIAgent.objects.select_related('course').get(id=agent_id)
        except CourseAIAgent.DoesNotExist:
            return Response({"detail": "Agent not found."}, status=status.HTTP_404_NOT_FOUND)

        if not can_student_access_agent(request.user, agent):
            return Response({"detail": "You do not have access to this AI assistant."}, status=status.HTTP_403_FORBIDDEN)

        conversation = AIConversation.objects.create(
            student=request.user,
            agent=agent,
            title=f"{agent.course.title} Chat"
        )

        return Response(AIConversationSerializer(conversation).data, status=status.HTTP_201_CREATED)

class StudentAvailableAgentsAPIView(generics.ListAPIView):
    serializer_class = CourseAIAgentSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        agents = CourseAIAgent.objects.select_related('course').filter(
            is_active=True,
            course__is_published=True,
            course__status='published'
        )

        allowed_ids = []
        for agent in agents:
            if can_student_access_agent(self.request.user, agent):
                allowed_ids.append(agent.id)

        return CourseAIAgent.objects.filter(id__in=allowed_ids)
    
class StudentAIConversationListAPIView(generics.ListAPIView):
    serializer_class = AIConversationSerializer
    permission_classes = [IsAuthenticated, IsStudentUserRole]

    def get_queryset(self):
        return AIConversation.objects.filter(
            student=self.request.user,
            is_active=True
        ).select_related(
            'agent',
            'agent__course'
        ).prefetch_related(
            'messages'
        ).order_by('-updated_at')
    

class StudentAskAIApiView(APIView):
    permission_classes = [IsAuthenticated, IsStudentUserRole]
    throttle_classes = [AIRateThrottle]

    def post(self, request, conversation_id):
        question = request.data.get("question", "").strip()

        if not question:
            return Response({"detail": "question is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            conversation = AIConversation.objects.select_related(
                'student',
                'agent',
                'agent__course'
            ).get(id=conversation_id, student=request.user, is_active=True)
        except AIConversation.DoesNotExist:
            return Response({"detail": "Conversation not found."}, status=status.HTTP_404_NOT_FOUND)

        agent = conversation.agent

        if not can_student_access_agent(request.user, agent):
            return Response({"detail": "You do not have access to this AI assistant."}, status=status.HTTP_403_FORBIDDEN)

        user_msg = AIMessage.objects.create(
            conversation=conversation,
            role='user',
            content=question
        )

        context = build_agent_context(agent)

        try:
            gemini = GeminiService()
            answer = gemini.generate_answer(
                model_name=agent.model_name,
                system_prompt=agent.system_prompt,
                context=context,
                question=question
            )
        except Exception as e:
            return Response(
                {"detail": f"AI response failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        assistant_msg = AIMessage.objects.create(
            conversation=conversation,
            role='assistant',
            content=answer
        )

        conversation.save(update_fields=['updated_at'])

        return Response({
            "question": AIMessageSerializer(user_msg).data,
            "answer": AIMessageSerializer(assistant_msg).data
        }, status=status.HTTP_200_OK)                                                                                                                                               
