from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Course, Module, Lesson, LessonVideo, LessonResource
from .serializers import (
    AdminCourseCreateUpdateSerializer,
    CourseDetailSerializer,
    ModuleSerializer,
    LessonSerializer,
    LessonVideoSerializer,
    LessonResourceSerializer,
)
from accounts.permissions import IsAdminUserRole


class AdminLessonVideoCreateAPIView(generics.CreateAPIView):
    queryset = LessonVideo.objects.select_related('lesson').all()
    serializer_class = LessonVideoSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

class AdminCourseListCreateAPIView(generics.ListCreateAPIView):
    queryset = Course.objects.all().order_by('-created_at')
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AdminCourseCreateUpdateSerializer
        return CourseDetailSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class AdminCourseRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Course.objects.all()
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return AdminCourseCreateUpdateSerializer
        return CourseDetailSerializer


class AdminModuleListCreateAPIView(generics.ListCreateAPIView):
    queryset = Module.objects.select_related('course').all().order_by('course', 'order')
    serializer_class = ModuleSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = super().get_queryset()
        course_id = self.request.query_params.get('course')
        if course_id:
            queryset = queryset.filter(course_id=course_id)
        return queryset


class AdminModuleRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Module.objects.select_related('course').all()
    serializer_class = ModuleSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminLessonListCreateAPIView(generics.ListCreateAPIView):
    queryset = Lesson.objects.select_related('module', 'module__course').all().order_by('module', 'order')
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = super().get_queryset()
        module_id = self.request.query_params.get('module')
        if module_id:
            queryset = queryset.filter(module_id=module_id)
        return queryset


class AdminLessonRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Lesson.objects.select_related('module', 'module__course').all()
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminLessonVideoRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = LessonVideo.objects.select_related('lesson').all()
    serializer_class = LessonVideoSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class AdminLessonResourceListCreateAPIView(generics.ListCreateAPIView):
    queryset = LessonResource.objects.select_related('lesson', 'lesson__module').all().order_by('-created_at')
    serializer_class = LessonResourceSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]

    def get_queryset(self):
        queryset = super().get_queryset()
        lesson_id = self.request.query_params.get('lesson')
        if lesson_id:
            queryset = queryset.filter(lesson_id=lesson_id)
        return queryset


class AdminLessonResourceRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = LessonResource.objects.select_related('lesson', 'lesson__module').all()
    serializer_class = LessonResourceSerializer
    permission_classes = [IsAuthenticated, IsAdminUserRole]


class PublicPublishedCourseListAPIView(generics.ListAPIView):
    queryset = Course.objects.filter(is_published=True, status='published').order_by('-created_at')
    serializer_class = CourseDetailSerializer
    permission_classes = [AllowAny]