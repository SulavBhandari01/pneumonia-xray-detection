import json
from django.test import TestCase
from .models import User


class AccountAPITests(TestCase):
    def post(self, route, payload):
        return self.client.post('/accounts/api/' + route + '/', json.dumps(payload), content_type='application/json')

    def test_anonymous_identity(self):
        self.assertEqual(self.client.get('/accounts/api/me/').json(), {'authenticated': False})

    def test_csrf_cookie(self):
        response = self.client.get('/accounts/api/csrf/')
        self.assertIn('csrfToken', response.json())
        self.assertIn('csrftoken', response.cookies)

    def test_registration_requires_approval(self):
        response = self.post('register', dict(username='newpatient', email='patient@example.com', password1='ExampleSecret!482', password2='ExampleSecret!482'))
        self.assertEqual(response.status_code, 200)
        user = User.objects.get(username='newpatient')
        self.assertEqual(user.status, User.Status.PENDING)
        self.assertIsNone(user.role)
        self.assertTrue(user.check_password('ExampleSecret!482'))
        self.assertEqual(self.post('login', dict(username=user.username, password='ExampleSecret!482')).status_code, 403)

    def test_invalid_registration(self):
        self.assertEqual(self.post('register', {}).status_code, 400)

    def test_login_logout_and_invalid_credentials(self):
        user = User.objects.create_user(username='doctor', password='ExampleSecret!482', role='DOCTOR', status='APPROVED')
        self.assertEqual(self.post('login', dict(username=user.username, password='wrong')).status_code, 400)
        self.assertEqual(self.post('login', dict(username=user.username, password='ExampleSecret!482')).status_code, 200)
        self.assertTrue(self.client.get('/accounts/api/me/').json()['authenticated'])
        self.assertEqual(self.post('logout', {}).status_code, 200)
        self.assertFalse(self.client.get('/accounts/api/me/').json()['authenticated'])

    def test_patient_cannot_manage_users(self):
        patient = User.objects.create_user(username='patient', role='PATIENT', status='APPROVED')
        self.client.force_login(patient)
        self.assertEqual(self.client.get('/accounts/api/users/').status_code, 403)
        self.assertEqual(self.client.get('/accounts/api/patients/').status_code, 403)

    def test_admin_can_approve_user(self):
        admin = User.objects.create_superuser(username='admin', password='ExampleSecret!482')
        patient = User.objects.create_user(username='patient')
        self.client.force_login(admin)
        self.assertEqual(self.post(f'users/{patient.pk}/update', dict(role='PATIENT', status='APPROVED')).status_code, 200)
        patient.refresh_from_db()
        self.assertEqual((patient.role, patient.status), ('PATIENT', 'APPROVED'))


class DatabaseConfigurationTests(TestCase):
    def test_default_database_is_sqlite(self):
        from django.conf import settings
        self.assertEqual(settings.DATABASES['default']['ENGINE'], 'django.db.backends.sqlite3')
