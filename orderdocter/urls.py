from django.urls import path
from .views import (
    register_choice_view, register_view, register_doctor_view,
    login_view, logout_view, home_view,
    doctors_by_specialization_view, public_doctor_profile_view,
    book_appointment_view, my_appointments_view, validate_email_view,
    doctor_profile_view, doctor_add_time_slot_view, doctor_delete_time_slot_view,
    patient_profile_view
)

urlpatterns = [
    path('register/', register_choice_view, name='register_choice'),
    path('register/patient/', register_view, name='register'),
    path('register/doctor/', register_doctor_view, name='register_doctor'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('', home_view, name='home'),

    path('my-appointments/', my_appointments_view, name='my_appointments'),
    path('patient/profile/', patient_profile_view, name='patient_profile'),

    path('doctor/profile/', doctor_profile_view, name='doctor_profile'),
    path('doctor/add-time-slot/', doctor_add_time_slot_view, name='doctor_add_time_slot'),
    path('doctor/delete-time-slot/<int:time_slot_id>/', doctor_delete_time_slot_view, name='doctor_delete_time_slot'),

    path('doctors/<int:doctor_id>/book/<int:time_slot_id>/', book_appointment_view, name='book_appointment'),
    path('doctors/<int:doctor_id>/', public_doctor_profile_view, name='public_doctor_profile'),
    path('doctors/<str:specialization>/', doctors_by_specialization_view, name='doctors'),
    path('validate-email/', validate_email_view, name='validate_email'),
]
