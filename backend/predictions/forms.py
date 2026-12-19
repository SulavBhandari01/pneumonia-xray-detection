from django import forms
from accounts.models import User
from .models import PredictionReport


class AdminUploadForm(forms.ModelForm):
    patient = forms.ModelChoiceField(
        queryset=User.objects.filter(role=User.Role.PATIENT, status=User.Status.APPROVED),
        required=False,
        help_text="Optionally assign to a patient",
    )

    class Meta:
        model = PredictionReport
        fields = ['patient', 'image']

