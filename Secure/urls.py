from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="home"),
    path("index.html", views.index, name="index"),
    path("CreateProfile.html", views.CreateProfile, name="CreateProfile"),
    path("CreateProfileData", views.CreateProfileData, name="CreateProfileData"),
    path("Hospital.html", views.Hospital, name="Hospital"),
    path("HospitalLogin", views.HospitalLogin, name="HospitalLogin"),
    path("HospitalDashboard", views.HospitalDashboard, name="HospitalDashboard"),
    path("UpdateDoctorAvailability", views.UpdateDoctorAvailability, name="UpdateDoctorAvailability"),
    path("AccessData.html", views.AccessData, name="AccessData"),
    path("PatientDataAccess", views.PatientDataAccess, name="PatientDataAccess"),
    path("Patient.html", views.Patient, name="Patient"),
    path("PatientLogin", views.PatientLogin, name="PatientLogin"),
    path("ConsultationHistory", views.ConsultationHistory, name="ConsultationHistory"),
    path(
        "StartConsultation/<int:patient_id>/<str:doctor_name>/",
        views.StartConsultation,
        name="StartConsultation",
    ),
    path(
        "Consultation/<int:consultation_id>/",
        views.PatientConsultation,
        name="PatientConsultation",
    ),
    path(
        "DoctorConsultation/<int:consultation_id>/",
        views.DoctorConsultationDetail,
        name="DoctorConsultationDetail",
    ),
]
