from django.urls import path
from .views import (
    AdminCourseListCreateAPIView,
    AdminCourseRetrieveUpdateAPIView,
    AdminModuleListCreateAPIView,
    AdminModuleRetrieveUpdateAPIView,
    AdminLessonListCreateAPIView,
    AdminLessonRetrieveUpdateAPIView,
    AdminLessonVideoCreateAPIView,
    AdminLessonVideoRetrieveUpdateAPIView,
    AdminLessonResourceListCreateAPIView,
    AdminLessonResourceRetrieveUpdateAPIView,
    PublicPublishedCourseListAPIView,
)
from .student_views import (
    StudentMyCoursesAPIView,
    StudentCourseDetailAPIView,
    StudentLessonDetailAPIView,
)

urlpatterns = [
    path('public/courses/', PublicPublishedCourseListAPIView.as_view(), name='public-course-list'),

    path('admin/courses/', AdminCourseListCreateAPIView.as_view(), name='admin-course-list-create'),
    path('admin/courses/<uuid:pk>/', AdminCourseRetrieveUpdateAPIView.as_view(), name='admin-course-detail'),

    path('admin/modules/', AdminModuleListCreateAPIView.as_view(), name='admin-module-list-create'),
    path('admin/modules/<uuid:pk>/', AdminModuleRetrieveUpdateAPIView.as_view(), name='admin-module-detail'),

    path('admin/lessons/', AdminLessonListCreateAPIView.as_view(), name='admin-lesson-list-create'),
    path('admin/lessons/<uuid:pk>/', AdminLessonRetrieveUpdateAPIView.as_view(), name='admin-lesson-detail'),

    path('admin/lesson-videos/', AdminLessonVideoCreateAPIView.as_view(), name='admin-lesson-video-create'),
    path('admin/lesson-videos/<uuid:pk>/', AdminLessonVideoRetrieveUpdateAPIView.as_view(), name='admin-lesson-video-detail'),    path('admin/lesson-resources/', AdminLessonResourceListCreateAPIView.as_view(), name='admin-lesson-resource-list-create'),
    path('admin/lesson-resources/<uuid:pk>/', AdminLessonResourceRetrieveUpdateAPIView.as_view(), name='admin-lesson-resource-detail'),

    path('student/my-courses/', StudentMyCoursesAPIView.as_view(), name='student-my-courses'),
    path('student/courses/<uuid:course_id>/', StudentCourseDetailAPIView.as_view(), name='student-course-detail'),
    path('student/lessons/<uuid:lesson_id>/', StudentLessonDetailAPIView.as_view(), name='student-lesson-detail'),
]