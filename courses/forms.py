from django import forms
from .models import Assignment

class EnrollmentForm(forms.Form):
    course_id = forms.IntegerField(widget=forms.HiddenInput)

class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ["file"]
