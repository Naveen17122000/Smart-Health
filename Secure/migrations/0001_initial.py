# Generated for the Smart Health Consulting chatbot integration.

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='DoctorStatus',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('doctor_name', models.CharField(max_length=50, unique=True)),
                ('display_name', models.CharField(blank=True, max_length=80)),
                ('is_available', models.BooleanField(default=False)),
                ('last_seen', models.DateTimeField(auto_now=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'ordering': ['doctor_name'],
            },
        ),
        migrations.CreateModel(
            name='PatientRecord',
            fields=[
                ('patient_id', models.AutoField(db_column='Patient_id', primary_key=True, serialize=False)),
                ('patient_name', models.CharField(max_length=50)),
                ('age', models.PositiveIntegerField()),
                ('problem_desc', models.TextField(max_length=500)),
                ('profile_date', models.DateTimeField()),
                ('access_data', models.CharField(blank=True, max_length=200)),
                ('gender', models.CharField(max_length=30)),
                ('contact_no', models.CharField(max_length=12)),
                ('address', models.CharField(max_length=100)),
                ('blockchain_hash', models.CharField(max_length=200)),
                ('revenue', models.FloatField(default=0)),
            ],
            options={
                'ordering': ['patient_id'],
                'db_table': 'patients',
            },
        ),
        migrations.CreateModel(
            name='Consultation',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('doctor_name', models.CharField(max_length=50)),
                ('reason', models.CharField(blank=True, max_length=255)),
                ('status', models.CharField(choices=[('active', 'Active'), ('escalated', 'Escalated'), ('closed', 'Closed')], default='active', max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('patient', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='consultations', to='Secure.PatientRecord')),
            ],
            options={
                'ordering': ['-updated_at'],
            },
        ),
        migrations.CreateModel(
            name='ChatMessage',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('sender_role', models.CharField(choices=[('patient', 'Patient'), ('doctor', 'Doctor'), ('bot', 'Chatbot')], max_length=20)),
                ('sender_name', models.CharField(max_length=80)),
                ('message', models.TextField()),
                ('is_automatic', models.BooleanField(default=False)),
                ('reviewed_by_doctor', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('consultation', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='messages', to='Secure.Consultation')),
            ],
            options={
                'ordering': ['created_at'],
            },
        ),
    ]
