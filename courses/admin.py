from django.contrib import admin
from .models import Course, StudentProfile, Enrollment, Assignment

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    search_fields = ["roll_number", "user__username"]

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_filter = ["department", "instructor"]
    search_fields = ["title", "description"]

admin.site.register(Enrollment)
admin.site.register(Assignment)
