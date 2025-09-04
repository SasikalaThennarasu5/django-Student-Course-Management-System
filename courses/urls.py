from django.urls import path
from . import views

urlpatterns = [
    path("", views.CourseListView.as_view(), name="course_list"),
    path("course/<int:pk>/", views.CourseDetailView.as_view(), name="course_detail"),
    path("course/<int:pk>/enroll/", views.enroll_course, name="course_enroll"),
    path("course/<int:pk>/drop/", views.drop_course, name="course_drop"),
    path("course/<int:course_id>/assignment/upload/", views.AssignmentUploadView.as_view(), name="assignment_upload"),
    path("assignment/<int:pk>/grade/", views.GradeAssignmentView.as_view(), name="assignment_grade"),
]
