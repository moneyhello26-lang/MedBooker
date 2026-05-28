from django import forms
from email_validator import validate_email, EmailNotValidError
from .models import People, Doctor, DoctorTimeSlot, Appointment, Hospital

class PeopleForm(forms.ModelForm):
    class Meta:
        model = People
        fields = ['last_name', 'first_name', 'age', 'gender', 'email', 'password']
        widgets = {
            'password': forms.PasswordInput(),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'last_name': 'Фамилия',
            'first_name': 'Имя',
            'age': 'Возраст',
            'gender': 'Пол',
            'email': 'Email',
            'password': 'Пароль',
        }

class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['last_name', 'first_name', 'age', 'gender', 'specialization', 'hospital', 'email', 'password']
        widgets = {
            'password': forms.PasswordInput(),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'last_name': 'Фамилия',
            'first_name': 'Имя',
            'age': 'Возрост',
            'gender': 'Пол',
            'specialization': 'Специализация',
            'hospital': 'Больница',
            'email': 'Email',
            'password': 'Пароль',
        }

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'date_slot']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-control'}),
            'date_slot': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'patient': 'Пациент',
            'date_slot': 'Время приема',
        }

class DoctorTimeSlotForm(forms.ModelForm):
    class Meta:
        model = DoctorTimeSlot
        fields = ['doctor', 'date_time']
        widgets = {
            'doctor': forms.Select(attrs={'class': 'form-control'}),
            'date_time': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }
        labels = {
            'doctor': 'Доктор',
            'date_time': 'Дата и время приема',
        }

class HospitalForm(forms.ModelForm):
    class Meta:
        model = Hospital
        fields = ['name', 'address', 'phone']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'name': 'Название',
            'address': 'Адрес',
            'phone': 'Телефон',
        }

class LoginForm(forms.Form):
    email = forms.EmailField(label='Email')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)
    
class RegisterForm(forms.ModelForm):
    password_confirm = forms.CharField(label='Подтверждение пароля', widget=forms.PasswordInput)

    class Meta:
        model = People
        fields = ['last_name', 'first_name', 'age', 'gender', 'email', 'password']
        widgets = {
            'password': forms.PasswordInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'last_name': 'Фамилия',
            'first_name': 'Имя',
            'age': 'Возраст',   
            'gender': 'Пол',
            'email': 'Email',
            'password': 'Пароль',
        }
    
    def clean_email(self):
        email = self.cleaned_data.get('email')

        try:
            validated_email = validate_email(
                email, 
                check_deliverability=True
            )
            email = validated_email.email
        except EmailNotValidError:
            raise forms.ValidationError("Email имеет недопустимый формат или несуществующий домен.")

        if People.objects.filter(email=email).exists():
            raise forms.ValidationError("Email уже зарегистрирован.")
        
        return email
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        if password != password_confirm:
            raise forms.ValidationError("Пароли не совпадают.")
        return cleaned_data


class DoctorRegisterForm(forms.ModelForm):
    password_confirm = forms.CharField(label='Подтверждение пароля', widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Doctor
        fields = ['last_name', 'first_name', 'age', 'gender', 'specialization', 'hospital', 'email', 'password']
        widgets = {
            'password': forms.PasswordInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'hospital': forms.Select(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'last_name': 'Фамилия',
            'first_name': 'Имя',
            'age': 'Возраст',
            'gender': 'Пол',
            'specialization': 'Специализация',
            'hospital': 'Больница',
            'email': 'Email',
            'password': 'Пароль',
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')

        try:
            validated_email = validate_email(
                email,
                check_deliverability=True
            )
            email = validated_email.email
        except EmailNotValidError:
            raise forms.ValidationError("Email имеет недопустимый формат или несуществующий домен.")

        if Doctor.objects.filter(email=email).exists():
            raise forms.ValidationError("Email уже зарегистрирован.")

        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        if password != password_confirm:
            raise forms.ValidationError("Пароли не совпадают.")
        return cleaned_data