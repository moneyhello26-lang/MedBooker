from django.db import models
import uuid

# Create your models here.


class People(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
    ]
    
    last_name = models.CharField(max_length=100, verbose_name="Фамилия")
    first_name = models.CharField(max_length=100, verbose_name="Имя")
    age = models.IntegerField(verbose_name="Возраст")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, verbose_name="Пол")
    email = models.EmailField(max_length=254, verbose_name="Email")
    password = models.CharField(max_length=100, verbose_name="Пароль")
    is_active = models.BooleanField(default=False)  # Track email confirmation status
    confirmation_token = models.CharField(max_length=100, null=True, blank=True)  # Token for email confirmation

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    class Meta:
        verbose_name = "Пациент"
        verbose_name_plural = "Пациенты"

class Hospital(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название")
    address = models.CharField(max_length=200, verbose_name="Адрес")
    phone = models.CharField(max_length=20, verbose_name="Телефон")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Больница"
        verbose_name_plural = "Больницы"



class Doctor(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
    ]
    
    last_name = models.CharField(max_length=100, verbose_name="Фамилия")
    first_name = models.CharField(max_length=100, verbose_name="Имя")
    age = models.IntegerField(verbose_name="Возраст")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, verbose_name="Пол")
    specialization = models.CharField(max_length=100, verbose_name="Специализация")
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, verbose_name="Больница")
    email = models.EmailField(max_length=254, verbose_name="Email")
    password = models.CharField(max_length=100, verbose_name="Пароль")

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    class Meta:
        verbose_name = "Доктор"
        verbose_name_plural = "Доктора"

class DoctorTimeSlot(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, verbose_name="Доктор")
    date_time = models.DateTimeField(verbose_name="Дата и время приема")
    is_booked = models.BooleanField(default=False, verbose_name="Забронировано")

    def __str__(self):
        return f"{self.doctor} - {self.date_time}"

    class Meta:
        verbose_name = "Время приема"
        verbose_name_plural = "Время приема"
    

class Appointment(models.Model):
    patient = models.ForeignKey(People, on_delete=models.CASCADE, verbose_name="Пациент")
    date_slot = models.ForeignKey(DoctorTimeSlot, on_delete=models.CASCADE, verbose_name="Время приема")

    def __str__(self):
        return f"Прием {self.patient} у {self.date_slot.doctor} в {self.date_slot.date_time}"

    class Meta:
        verbose_name = "Прием"
        verbose_name_plural = "Приемы"