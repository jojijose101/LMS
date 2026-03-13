from django.urls import path
from .views import (
    MeAPIView,
    AdminUserCreateAPIView,
    AdminUserListAPIView,
    AdminUserBlockAPIView,
    AdminUserUnblockAPIView,
)

urlpatterns = [
    path('me/', MeAPIView.as_view(), name='me'),
    path('admin/users/', AdminUserListAPIView.as_view(), name='admin-user-list'),
    path('admin/users/create/', AdminUserCreateAPIView.as_view(), name='admin-user-create'),
    path('admin/users/<uuid:user_id>/block/', AdminUserBlockAPIView.as_view(), name='admin-user-block'),
    path('admin/users/<uuid:user_id>/unblock/', AdminUserUnblockAPIView.as_view(), name='admin-user-unblock'),
]