from io import BytesIO
from tempfile import TemporaryDirectory
import os
from unittest import skipUnless
from unittest.mock import patch
from PIL import Image
from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import User
from .models import PredictionReport
from .services.model_inference import PredictionResult


class ReportAPITests(TestCase):
    def setUp(self):
        self.patient = User.objects.create_user(username='patient', role='PATIENT', status='APPROVED')
        self.other = User.objects.create_user(username='other', role='PATIENT', status='APPROVED')
        self.report = PredictionReport.objects.create(patient=self.patient, predicted_label='Normal', probability=.98, image='test.png')
        PredictionReport.objects.create(patient=self.other, predicted_label='Pneumonia', probability=.97, image='other.png')

    def test_anonymous_cannot_access_reports(self):
        self.assertEqual(self.client.get('/api/reports/').status_code, 302)

    def test_patient_sees_only_own_reports(self):
        self.client.force_login(self.patient)
        reports = self.client.get('/api/reports/').json()['reports']
        self.assertEqual([r['id'] for r in reports], [self.report.pk])
        other = PredictionReport.objects.get(patient=self.other)
        self.assertEqual(self.client.get(f'/api/reports/{other.pk}/').status_code, 404)

    def test_doctor_sees_all_reports(self):
        doctor = User.objects.create_user(username='doctor', role='DOCTOR', status='APPROVED')
        self.client.force_login(doctor)
        self.assertEqual(len(self.client.get('/api/reports/').json()['reports']), 2)

    def test_stats_are_scoped_to_patient(self):
        self.client.force_login(self.patient)
        data = self.client.get('/api/stats/reports/').json()
        self.assertEqual(data['total_reports'], 1)
        self.assertEqual(data['normal_count'], 1)
        self.assertEqual(data['pneumonia_count'], 0)
        self.assertEqual(len(data['last_7_days']), 7)

    def test_upload_requires_image(self):
        self.client.force_login(self.patient)
        self.assertEqual(self.client.post('/api/upload/').status_code, 400)

    def test_invalid_image_does_not_create_report(self):
        self.client.force_login(self.patient)
        response = self.client.post('/api/upload/', {'image': SimpleUploadedFile('bad.png', b'not an image')})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(PredictionReport.objects.count(), 2)

    def test_upload_generates_report_and_pdf(self):
        self.client.force_login(self.patient)
        image = BytesIO()
        Image.new('RGB', (320, 320)).save(image, format='PNG')
        with TemporaryDirectory() as media, override_settings(MEDIA_ROOT=media), patch('predictions.views.predict_image', return_value=PredictionResult('Normal', .98)):
            response = self.client.post('/api/upload/', {'image': SimpleUploadedFile('scan.png', image.getvalue(), content_type='image/png')})
            self.assertEqual(response.status_code, 200, response.content)
            report = PredictionReport.objects.get(pk=response.json()['id'])
            self.assertEqual(report.patient, self.patient)
            self.assertEqual(report.predicted_label, 'Normal')
            with report.pdf.open('rb') as pdf:
                self.assertTrue(pdf.read().startswith(b'%PDF'))


class ModelDiscoveryTests(TestCase):
    def test_repo_lowercase_model_folder_is_discovered(self):
        from django.conf import settings
        from pathlib import Path
        self.assertEqual(Path(settings.MODEL_PATH), settings.BASE_DIR.parent / 'model' / 'pneumonia_cnn_model.h5')


class RealModelTests(TestCase):
    @skipUnless(os.getenv('RUN_MODEL_TESTS') == '1', 'Set RUN_MODEL_TESTS=1 with TensorFlow and model installed')
    def test_model_loads_and_predicts(self):
        from .services.model_inference import predict_image
        prediction = predict_image(Image.new('RGB', (224, 224)))
        self.assertIn(prediction.label, ['Normal', 'Pneumonia', 'Tuberculosis'])
        self.assertGreaterEqual(prediction.probability, 0)
        self.assertLessEqual(prediction.probability, 1)
        self.assertAlmostEqual(sum(prediction.probs.values()), 1, places=4)


class PDFDisplayTests(TestCase):
    def test_pdf_groups_display_without_changing_source_probabilities(self):
        from pathlib import Path
        from .services.pdf_utils import generate_report_pdf
        probs = {'Normal': .1, 'Pneumonia': .2, 'Tuberculosis': .7}
        with patch('predictions.services.pdf_utils.canvas.Canvas') as canvas:
            generate_report_pdf(Path('missing.png'), 'Tuberculosis', .7, probs)
            text = '\n'.join(str(call.args[-1]) for method in ['drawString', 'drawCentredString', 'drawRightString'] for call in getattr(canvas.return_value, method).call_args_list)
        self.assertNotIn('tuberculosis', text.lower())
        self.assertIn('PNEUMONIA', text)
        self.assertIn('Pneumonia: 90.0%', text)
        self.assertIn('Original model confidence: 70.0%', text)
        self.assertIn('not a retrained two-class model', text)
        self.assertEqual(probs['Tuberculosis'], .7)

    def test_existing_download_is_regenerated_and_authorized(self):
        owner = User.objects.create_user(username='pdf-owner', role='PATIENT', status='APPROVED')
        other = User.objects.create_user(username='pdf-other', role='PATIENT', status='APPROVED')
        report = PredictionReport.objects.create(patient=owner, predicted_label='Tuberculosis', probability=.7, image='test.png', pdf='old.pdf')
        self.client.force_login(other)
        with patch('predictions.views.generate_report_pdf', return_value=b'%PDF-refreshed') as generate:
            self.assertEqual(self.client.get(f'/reports/{report.pk}/pdf/').status_code, 404)
            generate.assert_not_called()
            self.client.force_login(owner)
            response = self.client.get(f'/reports/{report.pk}/pdf/')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(b''.join(response.streaming_content), b'%PDF-refreshed')
            self.assertIn('attachment', response['Content-Disposition'])
        report.refresh_from_db()
        self.assertEqual(report.predicted_label, 'Tuberculosis')
