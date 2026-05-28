from django.contrib import admin

# Register your models here.

from .models import People, Hospital, Doctor, DoctorTimeSlot, Appointment
admin.site.register(People)
admin.site.register(Hospital)
admin.site.register(Doctor)
admin.site.register(DoctorTimeSlot)
admin.site.register(Appointment)

