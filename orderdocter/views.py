from django.shortcuts import render, redirect
from .models import People, Hospital, Doctor, DoctorTimeSlot, Appointment
from .forms import RegisterForm, LoginForm, DoctorRegisterForm
from django.http import HttpResponse, HttpRequest, Http404, JsonResponse
from django.views.decorators.http import require_http_methods
from email_validator import validate_email, EmailNotValidError


def register_choice_view(req: HttpRequest) -> HttpResponse:
    return render(req, 'register_choice.html')


def register_view(req: HttpRequest) -> HttpResponse:
    if req.method == 'POST':
        form = RegisterForm(req.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True
            user.save()
            return redirect('login')
        else:
            return render(req, 'register.html', {'form': form})
    else:
        form = RegisterForm()
    return render(req, 'register.html', {'form': form})


def register_doctor_view(req: HttpRequest) -> HttpResponse:
    hospitals = Hospital.objects.all()
    if req.method == 'POST':
        form = DoctorRegisterForm(req.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
        else:
            return render(req, 'register_doctor.html', {'form': form, 'hospitals': hospitals})
    else:
        form = DoctorRegisterForm()
    return render(req, 'register_doctor.html', {'form': form, 'hospitals': hospitals})


def login_view(req: HttpRequest) -> HttpResponse:
    if req.method == 'POST':
        email = req.POST.get('email', '').strip()
        password = req.POST.get('password', '').strip()
        
        if not email or not password:
            return render(req, 'login.html', {
                'error': 'Введите email и пароль.'
            })
        
        try:
            doctor = Doctor.objects.get(email=email, password=password)
            req.session['doctor_id'] = doctor.id
            req.session.pop('patient_id', None)
            return redirect('doctor_profile')
        except Doctor.DoesNotExist:
            pass
        
        try:
            user = People.objects.get(email=email)
            if user.password != password:
                return render(req, 'login.html', {
                    'error': 'Неверный email или пароль.'
                })
            req.session['patient_id'] = user.id
            req.session.pop('doctor_id', None)
            return redirect('home')
        except People.DoesNotExist:
            return render(req, 'login.html', {
                'error': 'Неверный email или пароль.'
            })
    
    return render(req, 'login.html', {})


def logout_view(req: HttpRequest) -> HttpResponse:
    req.session.pop('patient_id', None)
    req.session.pop('doctor_id', None)
    return redirect('login')


def home_view(req: HttpRequest) -> HttpResponse:
    if req.session.get('doctor_id'):
        return redirect('doctor_profile')
    
    specializations = Doctor.objects.values_list('specialization', flat=True).distinct()
    return render(req, 'home.html', {'specializations': specializations})


def doctors_by_specialization_view(req: HttpRequest, specialization: str) -> HttpResponse:
    doctors = Doctor.objects.filter(specialization=specialization)
    return render(req, 'doctors_by_specialization.html', {'doctors': doctors, 'specialization': specialization})


def public_doctor_profile_view(req: HttpRequest, doctor_id: int) -> HttpResponse:
    try:
        doctor = Doctor.objects.get(id=doctor_id)
        time_slots = DoctorTimeSlot.objects.filter(doctor=doctor, is_booked=False)
        return render(req, 'doctor_profile.html', {'doctor': doctor, 'time_slots': time_slots})
    except Doctor.DoesNotExist:
        raise Http404("Доктор не найден.")


def book_appointment_view(req: HttpRequest, doctor_id: int, time_slot_id: int) -> HttpResponse:
    try:
        doctor = Doctor.objects.get(id=doctor_id)
        time_slot = DoctorTimeSlot.objects.get(id=time_slot_id, doctor=doctor, is_booked=False)

        patient_id = req.session.get('patient_id')

        if not patient_id:
            return redirect('login')

        patient = People.objects.get(id=patient_id)

        appointment = Appointment(patient=patient, date_slot=time_slot)
        appointment.save()

        time_slot.is_booked = True
        time_slot.save()

        return redirect('my_appointments')
    except (Doctor.DoesNotExist, DoctorTimeSlot.DoesNotExist):
        raise Http404("Доктор или временной слот не найден.")


def my_appointments_view(req: HttpRequest) -> HttpResponse:
    patient_id = req.session.get('patient_id')

    if not patient_id:
        return redirect('login')

    patient = People.objects.get(id=patient_id)
    appointments = Appointment.objects.filter(patient=patient).select_related('date_slot')

    return render(req, 'my_appointments.html', {'appointments': appointments})


@require_http_methods(["POST"])
def validate_email_view(req: HttpRequest) -> JsonResponse:
    import json
    
    try:
        data = json.loads(req.body)
        email = data.get('email', '').strip()
        
        if not email:
            return JsonResponse({
                'valid': False,
                'message': 'Email не может быть пустым'
            })
        
        try:
            validated_email = validate_email(
                email, 
                check_deliverability=True
            )
            email = validated_email.email
        except EmailNotValidError as e:
            return JsonResponse({
                'valid': False,
                'message': f'Email имеет недопустимый формат или несуществующий домен: {str(e)}'
            })
        
        if People.objects.filter(email=email).exists():
            return JsonResponse({
                'valid': False,
                'message': 'Email уже зарегистрирован'
            })
        
        return JsonResponse({
            'valid': True,
            'message': 'Email валиден'
        })
        
    except Exception as e:
        return JsonResponse({
            'valid': False,
            'message': f'Ошибка проверки email: {str(e)}'
        })


def doctor_profile_view(req: HttpRequest) -> HttpResponse:
    doctor_id = req.session.get('doctor_id')
    
    if not doctor_id:
        return redirect('login')
    
    try:
        doctor = Doctor.objects.get(id=doctor_id)
        time_slots = DoctorTimeSlot.objects.filter(doctor=doctor).order_by('date_time')
        return render(req, 'doctor_dashboard.html', {
            'doctor': doctor,
            'time_slots': time_slots
        })
    except Doctor.DoesNotExist:
        req.session.pop('doctor_id', None)
        return redirect('login')


def doctor_add_time_slot_view(req: HttpRequest) -> HttpResponse:
    doctor_id = req.session.get('doctor_id')
    
    if not doctor_id:
        return redirect('login')
    
    if req.method == 'POST':
        try:
            doctor = Doctor.objects.get(id=doctor_id)
            date_time = req.POST.get('date_time')
            
            if date_time:
                time_slot = DoctorTimeSlot(doctor=doctor, date_time=date_time)
                time_slot.save()
        except Doctor.DoesNotExist:
            req.session.pop('doctor_id', None)
            return redirect('login')
    
    return redirect('doctor_profile')


def doctor_delete_time_slot_view(req: HttpRequest, time_slot_id: int) -> HttpResponse:
    doctor_id = req.session.get('doctor_id')
    
    if not doctor_id:
        return redirect('login')
    
    try:
        time_slot = DoctorTimeSlot.objects.get(id=time_slot_id, doctor_id=doctor_id)
        if not time_slot.is_booked:
            time_slot.delete()
    except DoctorTimeSlot.DoesNotExist:
        pass
    
    return redirect('doctor_profile')


def patient_profile_view(req: HttpRequest) -> HttpResponse:
    patient_id = req.session.get('patient_id')
    
    if not patient_id:
        return redirect('login')
    
    try:
        patient = People.objects.get(id=patient_id)
        appointments = Appointment.objects.filter(patient=patient).select_related('date_slot__doctor')
        return render(req, 'patient_profile.html', {
            'patient': patient,
            'appointments': appointments
        })
    except People.DoesNotExist:
        req.session.pop('patient_id', None)
        return redirect('login')
