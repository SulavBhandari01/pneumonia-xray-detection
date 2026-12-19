from django.core.management.base import BaseCommand
from django.conf import settings
from accounts.models import User


class Command(BaseCommand):
    help = 'Create a default admin user if none exists.'

    def handle(self, *args, **options):
        username = settings.DEFAULT_ADMIN_USERNAME
        email = settings.DEFAULT_ADMIN_EMAIL
        password = settings.DEFAULT_ADMIN_PASSWORD

        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write(self.style.SUCCESS('Superuser already exists. Skipping.'))
            return

        user, created = User.objects.get_or_create(username=username, defaults={
            'email': email,
            'status': User.Status.APPROVED,
        })
        user.set_password(password)
        user.is_staff = True
        user.is_superuser = True
        user.role = None
        user.status = User.Status.APPROVED
        user.save()
        self.stdout.write(self.style.SUCCESS(f"Created superuser '{username}'."))

