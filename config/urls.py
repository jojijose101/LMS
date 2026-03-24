from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts.auth_views import LMSLoginView
urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/auth/login/', LMSLoginView.as_view(), name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('api/accounts/', include('accounts.urls')),
    path('api/', include('courses.urls')),
    path('api/', include('enrollments.urls')),
    path('api/', include('progress.urls')),
    path('api/', include('batches.urls')),
    path('api/', include('chat.urls')),
    path('api/', include('ai_assistant.urls')),
    path('api/', include('analytics_app.urls')),
    path('api/', include('notifications.urls')),
    path('api/', include('assignments.urls')),
    path('api/', include('live_classes.urls')),
    path('api/', include('certificates.urls')),
    path('api/', include('quizzes.urls')),
    path('api/', include('core.urls')),
]