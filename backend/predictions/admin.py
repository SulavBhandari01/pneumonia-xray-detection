from django.contrib import admin
from .models import PredictionReport


@admin.register(PredictionReport)
class PredictionReportAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "predicted_label", "probability", "created_at")
    list_filter = ("predicted_label", "created_at")

