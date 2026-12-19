from io import BytesIO
from pathlib import Path
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone

from accounts.models import User
from .forms import AdminUploadForm
from .models import PredictionReport
from .services.model_inference import predict_image
from .services.pdf_utils import generate_report_pdf



@login_required
def home_view(request):
    return render(request, 'predictions/home.html')


def _is_admin(user: User) -> bool:
    return user.is_superuser or user.is_staff


@login_required
@user_passes_test(_is_admin)
def admin_dashboard(request):
    if request.method == 'POST':
        form = AdminUploadForm(request.POST, request.FILES)
        if form.is_valid():
            # Perform prediction from uploaded file without saving report yet
            uploaded_image = form.cleaned_data['image']
            try:
                from PIL import Image
                img = Image.open(uploaded_image)
                pred = predict_image(img)
                img.close()
                uploaded_image.seek(0)
            except Exception as e:
                messages.error(request, f"Processing failed: {e}")
                return redirect('admin_dashboard')

            report: PredictionReport = form.save(commit=False)
            report.predicted_label = pred.label
            report.probability = pred.probability
            report.save()

            # Generate PDF using the saved image path
            image_path = Path(report.image.path)
            meta = {
                'report_id': report.id,
                'patient': report.patient.username if report.patient else None,
                'created_at': report.created_at.strftime('%Y-%m-%d %H:%M') if report.created_at else '',
                'created_by': request.user.username,
            }
            pdf_bytes = generate_report_pdf(image_path, pred.label, pred.probability, getattr(pred, 'probs', None), meta)
            from django.core.files.base import ContentFile
            report.pdf.save(f"report_{report.id}.pdf", ContentFile(pdf_bytes))
            report.save()
            messages.success(request, f"Prediction: {pred.label} ({pred.probability:.2%})")
            return redirect('report_detail', pk=report.pk)
    else:
        form = AdminUploadForm()

    latest = PredictionReport.objects.order_by('-created_at')[:10]
    return render(request, 'predictions/admin_dashboard.html', {'form': form, 'latest': latest})


@login_required
def report_list(request):
    user: User = request.user
    if _is_admin(user) or user.role == User.Role.DOCTOR:
        reports = PredictionReport.objects.all().order_by('-created_at')
    else:
        reports = PredictionReport.objects.filter(patient=user).order_by('-created_at')
    return render(request, 'predictions/report_list.html', {'reports': reports})


@login_required
def report_detail(request, pk: int):
    report = get_object_or_404(PredictionReport, pk=pk)
    user: User = request.user
    if not (_is_admin(user) or user.role == User.Role.DOCTOR or report.patient_id == user.id):
        raise Http404()
    return render(request, 'predictions/report_detail.html', {'report': report})


@login_required
def report_pdf(request, pk: int):
    report = get_object_or_404(PredictionReport, pk=pk)
    user: User = request.user
    if not (_is_admin(user) or user.role == User.Role.DOCTOR or report.patient_id == user.id):
        raise Http404()
    pdf_bytes = generate_report_pdf(
        Path(report.image.path), report.predicted_label, report.probability,
        meta={
            'report_id': report.id,
            'patient': report.patient.username if report.patient else None,
            'created_at': report.created_at.strftime('%Y-%m-%d %H:%M'),
        },
    )
    return FileResponse(BytesIO(pdf_bytes), content_type='application/pdf',
                        as_attachment=True, filename=f'report_{report.pk}.pdf')


# --- JSON API endpoints for SPA ---

@login_required
@csrf_exempt  # For development ease; consider CSRF protection in production
@require_POST
def api_upload(request):
    user: User = request.user
    uploaded = request.FILES.get('image')
    if not uploaded:
        return JsonResponse({'ok': False, 'error': 'Missing image'}, status=400)

    # Determine target patient
    patient = None
    patient_username = request.POST.get('patient_username')

    if _is_admin(user) or user.role == User.Role.DOCTOR:
        if patient_username:
            try:
                patient = User.objects.get(username=patient_username)
            except User.DoesNotExist:
                return JsonResponse({'ok': False, 'error': 'Patient not found'}, status=404)
    else:
        # Allow patients to upload for themselves
        if getattr(user, 'role', None) == User.Role.PATIENT and user.is_approved():
            patient = user
        else:
            return JsonResponse({'ok': False, 'error': 'Forbidden'}, status=403)

    # Run prediction before saving report
    pred = None
    try:
        from PIL import Image
        uploaded.seek(0)
        with Image.open(uploaded) as img:
            pred = predict_image(img)
        
        uploaded.seek(0)
    except Exception as e:
        return JsonResponse({'ok': False, 'error': f'Image processing failed: {e}'}, status=400)

    # Validation passed - now save the report
    if pred is None:
        return JsonResponse({'ok': False, 'error': 'Prediction failed'}, status=500)

    report = PredictionReport(patient=patient, image=uploaded, predicted_label='', probability=0.0)
    report.save()

    image_path = Path(report.image.path)

    report.predicted_label = pred.label
    report.probability = pred.probability

    # Generate PDF
    from django.core.files.base import ContentFile
    meta = {
        'report_id': report.id,
        'patient': report.patient.username if report.patient else None,
        'created_at': report.created_at.strftime('%Y-%m-%d %H:%M') if report.created_at else '',
        'created_by': request.user.username,
        'model': getattr(settings, 'MODEL_VERSION', '') or Path(settings.MODEL_PATH).name,
    }
    pdf_bytes = generate_report_pdf(image_path, pred.label, pred.probability, getattr(pred, 'probs', None), meta)
    report.pdf.save(f"report_{report.id}.pdf", ContentFile(pdf_bytes))
    report.save()

    data = {
        'ok': True,
        'id': report.id,
        'predicted_label': report.predicted_label,
        'probability': report.probability,
        'image_url': request.build_absolute_uri(report.image.url),
        'pdf_url': request.build_absolute_uri(reverse('report_pdf', args=[report.pk])),
        'patient': patient_username or None,
        'created_at': report.created_at.isoformat(),
    }
    return JsonResponse(data)


@login_required
def api_reports(request):
    user: User = request.user
    if _is_admin(user) or getattr(user, 'role', None) == User.Role.DOCTOR:
        qs = PredictionReport.objects.all().order_by('-created_at')
    else:
        qs = PredictionReport.objects.filter(patient=user).order_by('-created_at')

    def serialize(r: PredictionReport):
        return {
            'id': r.id,
            'patient': r.patient.username if r.patient else None,
            'predicted_label': r.predicted_label,
            'probability': r.probability,
            'created_at': r.created_at.isoformat(),
            'image_url': request.build_absolute_uri(r.image.url) if r.image else None,
            'pdf_url': request.build_absolute_uri(reverse('report_pdf', args=[r.pk])),
        }

    return JsonResponse({'ok': True, 'reports': [serialize(r) for r in qs]})


@login_required
def api_report_detail(request, pk: int):
    report = get_object_or_404(PredictionReport, pk=pk)
    user: User = request.user
    if not (_is_admin(user) or getattr(user, 'role', None) == User.Role.DOCTOR or report.patient_id == user.id):
        raise Http404()
    data = {
        'id': report.id,
        'patient': report.patient.username if report.patient else None,
        'predicted_label': report.predicted_label,
        'probability': report.probability,
        'created_at': report.created_at.isoformat(),
        'image_url': request.build_absolute_uri(report.image.url) if report.image else None,
        'pdf_url': request.build_absolute_uri(reverse('report_pdf', args=[report.pk])),
    }
    return JsonResponse({'ok': True, 'report': data})


@login_required
def api_report_stats(request):
    user: User = request.user
    if _is_admin(user) or getattr(user, 'role', None) == User.Role.DOCTOR:
        qs = PredictionReport.objects.all()
    else:
        qs = PredictionReport.objects.filter(patient=user)

    total = qs.count()
    pneumonia_count = qs.filter(predicted_label__iexact='Pneumonia').count()
    normal_count = qs.filter(predicted_label__iexact='Normal').count()
    tuberculosis_count = qs.filter(predicted_label__iexact='Tuberculosis').count()
    unique_patients = qs.values('patient_id').exclude(patient_id__isnull=True).distinct().count()

    today = timezone.localdate()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    last7 = []
    for d in days:
        c = qs.filter(created_at__date=d).count()
        last7.append({'date': d.isoformat(), 'count': c})

    return JsonResponse({
        'ok': True,
        'total_reports': total,
        'pneumonia_count': pneumonia_count,
        'normal_count': normal_count,
        'unique_patients': unique_patients,
        'tuberculosis_count': tuberculosis_count,
        'last_7_days': last7,
    })
