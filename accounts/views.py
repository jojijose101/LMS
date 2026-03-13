from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import User
from .serializers import UserSerializer, AdminCreateUserSerializer
from .permissions import IsAdminUserRole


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

    def get_queryset(self):
        role = self.request.query_params.get('role')
        queryset = User.objects.all().order_by('-created_at')

        if role:
            queryset = queryset.filter(role=role)

        return queryset


class AdminUserBlockAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def post(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        user.is_blocked = True
        user.save(update_fields=['is_blocked', 'updated_at'])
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
        return Response({'detail': 'User unblocked successfully.'})