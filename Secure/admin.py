from django.contrib import admin

from .models import ChatMessage, Consultation, DoctorStatus, PatientRecord


@admin.register(PatientRecord)
class PatientRecordAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'patient_name', 'age', 'gender', 'access_data', 'revenue')
    search_fields = ('patient_name', 'problem_desc', 'contact_no')


@admin.register(DoctorStatus)
class DoctorStatusAdmin(admin.ModelAdmin):
    list_display = ('doctor_name', 'display_name', 'is_available', 'last_seen')
    list_filter = ('is_available',)


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'doctor_name', 'status', 'updated_at')
    list_filter = ('status', 'doctor_name')
    search_fields = ('patient__patient_name', 'doctor_name', 'reason')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'consultation', 'sender_role', 'sender_name', 'is_automatic', 'reviewed_by_doctor', 'created_at')
    list_filter = ('sender_role', 'is_automatic', 'reviewed_by_doctor')
    search_fields = ('sender_name', 'message')
