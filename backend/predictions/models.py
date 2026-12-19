from django.conf import settings
from django.db import models


def upload_to(instance, filename):
    return f"uploads/xrays/{instance.id or 'new'}/{filename}"


def pdf_upload_to(instance, filename):
    return f"reports/{instance.id or 'new'}/{filename}"


class PredictionReport(models.Model):
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='prediction_reports',
        null=True,
        blank=True,
    )
    image = models.ImageField(upload_to=upload_to)
    predicted_label = models.CharField(max_length=32)
    probability = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    pdf = models.FileField(upload_to=pdf_upload_to, null=True, blank=True)

    def __str__(self):
        who = self.patient.username if self.patient else 'Unassigned'
        return f"Report #{self.pk} ({who}) - {self.predicted_label}"
