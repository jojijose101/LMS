from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import User
from .serializers import UserSerializer, AdminCreateUserSerializer
from .permissions import IsAdminUserRole
from auditlog_app.utils import create_audit_log
from rest_framework import filters
from django_filters.rest_framework import DjangoFilterBackend


class MeAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class AdminUserCreateAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = AdminCreateUserSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminUserListAPIView(generics.ListAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['role', 'is_active', 'is_blocked']
    search_fields = ['full_name', 'email', 'phone']
    ordering_fields = ['created_at', 'full_name']
    ordering = ['-created_at']

    def get_queryset(self):
        return User.objects.all()


class AdminUserBlockAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def post(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        user.is_blocked = True
        user.save(update_fields=['is_blocked', 'updated_at'])

        create_audit_log(
            user=request.user,
            action='blocked_user',
            target_model='User',
            target_id=user.id,
            metadata={'blocked_user_email': user.email}
        )

        return Response({'detail': 'User blocked successfully.'})


class AdminUserUnblockAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def post(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        user.is_blocked = False
        user.save(update_fields=['is_blocked', 'updated_at'])

        create_audit_log(
            user=request.user,
            action='unblocked_user',
            target_model='User',
            target_id=user.id,
            metadata={'unblocked_user_email': user.email}
        )

        return Response({'detail': 'User unblocked successfully.'})