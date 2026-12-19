from django.db import migrations, models
from django.conf import settings


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='PredictionReport',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='uploads/xrays/new/')),
                ('predicted_label', models.CharField(max_length=32)),
                ('probability', models.FloatField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('pdf', models.FileField(blank=True, null=True, upload_to='reports/new/')),
                ('patient', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE, related_name='prediction_reports', to=settings.AUTH_USER_MODEL)),
            ],
        ),
    ]

