from django.db import models


class PatientRecord(models.Model):
    patient_id = models.AutoField(db_column='Patient_id', primary_key=True)
    patient_name = models.CharField(max_length=50)
    age = models.PositiveIntegerField()
    problem_desc = models.TextField(max_length=500)
    profile_date = models.DateTimeField()
    access_data = models.CharField(max_length=200, blank=True)
    gender = models.CharField(max_length=30)
    contact_no = models.CharField(max_length=12)
    address = models.CharField(max_length=100)
    blockchain_hash = models.CharField(max_length=200)
    revenue = models.FloatField(default=0)

    class Meta:
        db_table = 'patients'
        ordering = ['patient_id']

    def __str__(self):
        return '{} - {}'.format(self.patient_id, self.patient_name)

    def allowed_doctors(self):
        return [doctor for doctor in self.access_data.split() if doctor]


class DoctorStatus(models.Model):
    doctor_name = models.CharField(max_length=50, unique=True)
    display_name = models.CharField(max_length=80, blank=True)
    is_available = models.BooleanField(default=False)
    last_seen = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['doctor_name']

    def __str__(self):
        return self.display_name or self.doctor_name


class Consultation(models.Model):
    STATUS_ACTIVE = 'active'
    STATUS_ESCALATED = 'escalated'
    STATUS_CLOSED = 'closed'
    STATUS_CHOICES = (
        (STATUS_ACTIVE, 'Active'),
        (STATUS_ESCALATED, 'Escalated'),
        (STATUS_CLOSED, 'Closed'),
    )

    patient = models.ForeignKey(PatientRecord, on_delete=models.CASCADE, related_name='consultations')
    doctor_name = models.CharField(max_length=50)
    reason = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return '{} with {}'.format(self.patient, self.doctor_name)


class ChatMessage(models.Model):
    SENDER_PATIENT = 'patient'
    SENDER_DOCTOR = 'doctor'
    SENDER_BOT = 'bot'
    SENDER_CHOICES = (
        (SENDER_PATIENT, 'Patient'),
        (SENDER_DOCTOR, 'Doctor'),
        (SENDER_BOT, 'Chatbot'),
    )

    consultation = models.ForeignKey(Consultation, on_delete=models.CASCADE, related_name='messages')
    sender_role = models.CharField(max_length=20, choices=SENDER_CHOICES)
    sender_name = models.CharField(max_length=80)
    message = models.TextField()
    is_automatic = models.BooleanField(default=False)
    reviewed_by_doctor = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return '{}: {}'.format(self.sender_name, self.message[:40])
