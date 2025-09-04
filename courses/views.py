from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, DetailView, CreateView

from .forms import EnrollmentForm, AssignmentForm
from .models import Course, Enrollment, StudentProfile, Assignment

def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created! Log in now.")
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})

class CourseListView(ListView):
    model = Course
    template_name = "courses/course_list.html"
    context_object_name = "courses"
    paginate_by = 5

    def get_queryset(self):
        qs = Course.objects.all()
        dept = self.request.GET.get("department")
        if dept:
            qs = qs.filter(department__iexact=dept)
        return qs

class CourseDetailView(DetailView):
    model = Course
    template_name = "courses/course_detail.html"
    context_object_name = "course"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated and not self.request.user.is_staff:
            student = self.request.user.student_profile
            ctx["enrolled"] = Enrollment.objects.filter(student=student, course=self.object).first()
        return ctx

@login_required
def enroll_course(request, pk):
    course = get_object_or_404(Course, pk=pk)
    student = request.user.student_profile
    Enrollment.objects.get_or_create(student=student, course=course)
    messages.success(request, f"Enrolled in {course.title}")
    return redirect("course_detail", pk=pk)

@login_required
def drop_course(request, pk):
    course = get_object_or_404(Course, pk=pk)
    student = request.user.student_profile
    Enrollment.objects.filter(student=student, course=course).delete()
    messages.info(request, f"Dropped {course.title}")
    return redirect("course_detail", pk=pk)

class AssignmentUploadView(LoginRequiredMixin, CreateView):
    model = Assignment
    form_class = AssignmentForm
    template_name = "courses/assignment_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.enrollment = get_object_or_404(
            Enrollment, student=request.user.student_profile, course_id=self.kwargs["course_id"]
        )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.enrollment = self.enrollment
        messages.success(self.request, "Assignment uploaded!")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("course_detail", args=[self.enrollment.course.pk])

class GradeAssignmentView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Assignment
    template_name = "courses/assignment_grade.html"

    def test_func(self):
        return self.request.user == self.get_object().enrollment.course.instructor

    def post(self, request, *args, **kwargs):
        assignment = self.get_object()
        assignment.feedback = request.POST.get("feedback")
        assignment.enrollment.grade = request.POST.get("grade")
        assignment.enrollment.save()
        assignment.save()
        # email student
        send_mail(
            subject="Your assignment has been graded",
            message=f"Course: {assignment.enrollment.course.title}\nGrade: {assignment.enrollment.grade}\nFeedback: {assignment.feedback}",
            from_email=None,
            recipient_list=[assignment.enrollment.student.user.email],
            fail_silently=True,
        )
        messages.success(request, "Assignment graded and student notified.")
        return redirect("course_detail", pk=assignment.enrollment.course.pk)
