from django import forms
from .models import InterviewSession


class SessionForm(forms.ModelForm):
    class Meta:
        model = InterviewSession
        fields = ['role', 'difficulty']