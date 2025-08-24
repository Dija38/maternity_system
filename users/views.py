from django.shortcuts import get_object_or_404, redirect,render
from django.contrib.auth.models import User
from django.http import JsonResponse

from pregnancy.models import Appointment, MaternalHealthRecord, Pregnancy, RiskAssessment
from .models import StaffProfile, Patient,CustomUser
from django.db import transaction
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth import logout
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Count, Avg

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count
import json
from django.core.serializers.json import DjangoJSONEncoder

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt


def render_login_page(request):
    request.session.flush()  # Clear all session data
    request.session.modified = True  # Ensure session is fully cleared
    logout(request)  # Log out user if still authenticated
    
    response = render(request, 'login.html')
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    
    return response


@csrf_exempt
def handle_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_active:
                login(request, user)
                request.session['user_id'] = user.id  # Store session
                request.session.set_expiry(1800)  # Session expires in 30 minutes
                request.session.modified = True  # Ensure session refresh
                
                messages.success(request, "Login successful!")
                
                if user.user_type == 'patient':
                    return redirect('users:patient_dashboard')  
                elif user.user_type == 'staff':
                    return redirect('users:staff_dashboard')  
            else:
                messages.error(request, 'Your account is inactive.')
        else:
            messages.error(request, 'Invalid username or password.')

    return redirect('users:login')

@login_required
def handle_logout(request):
    logout(request)
    request.session.flush()  # Clears session data
    request.session.modified = True  # Force session expiration
    
    response = redirect('users:login')
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    
    messages.success(request, "You have been logged out.")
    return response


















from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Avg, Max
from django.http import JsonResponse
from datetime import datetime, timedelta, date
from django.utils import timezone
from pregnancy.models import (
    Pregnancy, MaternalHealthRecord, Appointment, 
    RiskAssessment, Delivery, Medication
)
from users.models import Patient, StaffProfile
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth
import json

@login_required
def patient_dashboard(request):
    # Ensure user is patient
    if request.user.user_type != 'patient':
        return redirect('users:login')
    
    try:
        patient = request.user.patient
    except:
        return redirect('users:login')
    
    # Get patient's pregnancies
    pregnancies = Pregnancy.objects.filter(patient=patient).order_by('-conception_date')
    current_pregnancy = pregnancies.filter(status='active').first()
    completed_pregnancies = pregnancies.filter(status='completed')
    
    # Get all appointments for this patient
    appointments = Appointment.objects.filter(patient=patient).order_by('-date', '-time')
    upcoming_appointments = appointments.filter(
        date__gte=date.today(), 
        status__in=['pending', 'scheduled']
    ).order_by('date', 'time')
    
    past_appointments = appointments.filter(
        Q(date__lt=date.today()) | Q(status='completed')
    ).order_by('-date', '-time')[:10]
    
    # Get health records for current pregnancy
    health_records = MaternalHealthRecord.objects.none()
    medications = Medication.objects.none()
    risk_assessment = None
    delivery = None
    
    if current_pregnancy:
        health_records = MaternalHealthRecord.objects.filter(
            pregnancy=current_pregnancy
        ).order_by('-date_recorded')
        
        medications = Medication.objects.filter(
            health_record__pregnancy=current_pregnancy
        ).order_by('-start_date')
        
        try:
            risk_assessment = RiskAssessment.objects.get(pregnancy=current_pregnancy)
        except RiskAssessment.DoesNotExist:
            risk_assessment = None
        
        try:
            delivery = Delivery.objects.get(pregnancy=current_pregnancy)
        except Delivery.DoesNotExist:
            delivery = None
    
    # Calculate pregnancy progress for current pregnancy
    pregnancy_progress = {}
    if current_pregnancy:
        today = date.today()
        conception_date = current_pregnancy.conception_date
        due_date = current_pregnancy.due_date
        
        total_days = (due_date - conception_date).days
        elapsed_days = (today - conception_date).days
        remaining_days = (due_date - today).days
        
        progress_percentage = min((elapsed_days / total_days) * 100, 100) if total_days > 0 else 0
        
        # Calculate weeks and days
        weeks_pregnant = elapsed_days // 7
        days_pregnant = elapsed_days % 7
        
        pregnancy_progress = {
            'weeks': weeks_pregnant,
            'days': days_pregnant,
            'total_days_elapsed': elapsed_days,
            'remaining_days': max(remaining_days, 0),
            'progress_percentage': round(progress_percentage, 1),
            'trimester': 1 if weeks_pregnant <= 12 else (2 if weeks_pregnant <= 26 else 3),
            'due_date': due_date,
            'conception_date': conception_date
        }
    
    # Get vital signs trends (last 6 records)
    vital_trends = {}
    if health_records.exists():
        recent_records = health_records[:6]
        vital_trends = {
            'dates': [record.date_recorded.strftime('%m/%d') for record in reversed(recent_records)],
            'weights': [float(record.weight) for record in reversed(recent_records)],
            'heart_rates': [record.fetal_heart_rate for record in reversed(recent_records)],
            'sugar_levels': [float(record.sugar_level) if record.sugar_level else None for record in reversed(recent_records)]
        }
        
        # Get latest vital signs
        latest_record = health_records.first()
        latest_vitals = {
            'weight': latest_record.weight,
            'blood_pressure': latest_record.blood_pressure,
            'sugar_level': latest_record.sugar_level,
            'heart_rate': latest_record.fetal_heart_rate,
            'date': latest_record.date_recorded
        }
    else:
        latest_vitals = None
    
    # Calculate appointment statistics
    appointment_stats = {
        'total': appointments.count(),
        'completed': appointments.filter(status='completed').count(),
        'upcoming': upcoming_appointments.count(),
        'cancelled': appointments.filter(status='cancelled').count(),
        'pending': appointments.filter(status='pending').count()
    }
    
    # Get pregnancy timeline for completed pregnancies
    pregnancy_timeline = []
    for pregnancy in completed_pregnancies:
        timeline_item = {
            'pregnancy': pregnancy,
            'health_records_count': MaternalHealthRecord.objects.filter(pregnancy=pregnancy).count(),
            'appointments_count': Appointment.objects.filter(pregnancy=pregnancy).count(),
        }
        try:
            timeline_item['delivery'] = Delivery.objects.get(pregnancy=pregnancy)
        except Delivery.DoesNotExist:
            timeline_item['delivery'] = None
        
        try:
            timeline_item['risk_assessment'] = RiskAssessment.objects.get(pregnancy=pregnancy)
        except RiskAssessment.DoesNotExist:
            timeline_item['risk_assessment'] = None
            
        pregnancy_timeline.append(timeline_item)
    
    # Get next appointment
    next_appointment = upcoming_appointments.first()
    
    # Health tips based on trimester (if pregnant)
    health_tips = []
    if current_pregnancy and pregnancy_progress:
        trimester = pregnancy_progress['trimester']
        if trimester == 1:
            health_tips = [
                "Take folic acid supplements daily",
                "Avoid alcohol, smoking, and raw foods",
                "Get plenty of rest and stay hydrated",
                "Schedule your first prenatal appointment"
            ]
        elif trimester == 2:
            health_tips = [
                "Continue prenatal vitamins",
                "Start gentle prenatal exercises",
                "Consider prenatal classes",
                "Monitor baby's movements"
            ]
        else:  # trimester 3
            health_tips = [
                "Prepare your hospital bag",
                "Practice breathing techniques",
                "Monitor contractions",
                "Get plenty of calcium and protein"
            ]
    
    # Recent activity (appointments + health records combined)
    recent_activity = []
    
    # Add recent appointments to activity
    for apt in past_appointments[:5]:
        recent_activity.append({
            'type': 'appointment',
            'date': apt.date,
            'title': f"Appointment with {apt.staff.first_name} {apt.staff.last_name}",
            'description': apt.reason_for_visit[:100] + "..." if len(apt.reason_for_visit) > 100 else apt.reason_for_visit,
            'status': apt.status,
            'icon': 'calendar-check'
        })
    
    # Add recent health records to activity
    for record in health_records[:5]:
        recent_activity.append({
            'type': 'health_record',
            'date': record.date_recorded,
            'title': f"Health Check by {record.assessed_by.first_name if record.assessed_by else 'Staff'}",
            'description': f"Weight: {record.weight}kg, BP: {record.blood_pressure}, HR: {record.fetal_heart_rate}bpm",
            'status': 'completed',
            'icon': 'heartbeat'
        })
    
    # Sort recent activity by date
    recent_activity.sort(key=lambda x: x['date'], reverse=True)
    recent_activity = recent_activity[:10]
    
    context = {
        'patient': patient,
        'current_pregnancy': current_pregnancy,
        'completed_pregnancies': completed_pregnancies,
        'pregnancy_progress': pregnancy_progress,
        'upcoming_appointments': upcoming_appointments[:5],  # Show only next 5
        'past_appointments': past_appointments,
        'health_records': health_records[:10],  # Show recent 10
        'medications': medications[:10],
        'risk_assessment': risk_assessment,
        'delivery': delivery,
        'vital_trends': json.dumps(vital_trends),
        'latest_vitals': latest_vitals,
        'appointment_stats': appointment_stats,
        'pregnancy_timeline': pregnancy_timeline,
        'next_appointment': next_appointment,
        'health_tips': health_tips,
        'recent_activity': recent_activity,
        'total_pregnancies': pregnancies.count(),
    }
    
    return render(request, 'patientsDashboard.html', context)

# # Patient Dashboard View
# @login_required
# def patient_dashboard(request):
#     user = request.user
#     if not hasattr(user, 'patient'):
#         return render(request, 'errors/403.html', {'message': 'Access Denied: Only patients can view this page'})
    
#     patient = user.patient
#     active_pregnancy = Pregnancy.objects.filter(patient=patient, status='active').first()
#     completed_pregnancies = Pregnancy.objects.filter(patient=patient, status='completed').count()
    
#     # Health Trends
#     weight_trends = MaternalHealthRecord.objects.filter(pregnancy=active_pregnancy).values('date_recorded').annotate(avg_weight=Avg('weight'))
#     fetal_heart_rate_trends = MaternalHealthRecord.objects.filter(pregnancy=active_pregnancy).values('date_recorded').annotate(avg_heart_rate=Avg('fetal_heart_rate'))
    
#     # Upcoming Appointments
#     upcoming_appointments = Appointment.objects.filter(patient=patient, status='scheduled').order_by('date')[:5]
    
#     context = {
#         'active_pregnancy': active_pregnancy,
#         'completed_pregnancies': completed_pregnancies,
#         'weight_trends': json.dumps(list(weight_trends), cls=DjangoJSONEncoder),
#         'fetal_heart_rate_trends': json.dumps(list(fetal_heart_rate_trends), cls=DjangoJSONEncoder),
#         'upcoming_appointments': upcoming_appointments
#     }
#     return render(request, 'patientsDashboard.html', context)














from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Avg
from django.http import JsonResponse
from datetime import datetime, timedelta, date
from django.utils import timezone
from pregnancy.models import (
    Pregnancy, MaternalHealthRecord, Appointment, 
    RiskAssessment, Delivery, Medication
)
from users.models import Patient, StaffProfile
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth, TruncYear
import json

@login_required
def staff_dashboard(request):
    # Ensure user is staff
    if request.user.user_type != 'staff':
        return redirect('users:login')
    
    try:
        staff_profile = request.user.staff_profile
    except:
        return redirect('users:login')
    
    # Get filter parameters
    filter_type = request.GET.get('filter', 'month')  # day, week, month, year
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    # Calculate date ranges based on filter
    today = date.today()
    if filter_type == 'day':
        date_from = today
        date_to = today
    elif filter_type == 'week':
        date_from = today - timedelta(days=today.weekday())
        date_to = date_from + timedelta(days=6)
    elif filter_type == 'month':
        date_from = today.replace(day=1)
        next_month = date_from.replace(month=date_from.month % 12 + 1, day=1) if date_from.month < 12 else date_from.replace(year=date_from.year + 1, month=1, day=1)
        date_to = next_month - timedelta(days=1)
    elif filter_type == 'year':
        date_from = today.replace(month=1, day=1)
        date_to = today.replace(month=12, day=31)
    
    # Override with custom dates if provided
    if start_date:
        date_from = datetime.strptime(start_date, '%Y-%m-%d').date()
    if end_date:
        date_to = datetime.strptime(end_date, '%Y-%m-%d').date()

    # Base querysets
    pregnancies = Pregnancy.objects.all()
    appointments = Appointment.objects.all()
    health_records = MaternalHealthRecord.objects.all()
    risk_assessments = RiskAssessment.objects.all()
    deliveries = Delivery.objects.all()
    
    # Filter by staff type permissions
    if staff_profile.staff_type == 'clerk':
        # Clerks see limited data - mainly appointments and basic stats
        appointments = appointments.filter(created_by=request.user)
    elif staff_profile.staff_type == 'mid_wife':
        # Mid wives see their assigned cases
        appointments = appointments.filter(staff=staff_profile)
        health_records = health_records.filter(assessed_by=staff_profile)
        risk_assessments = risk_assessments.filter(assessed_by=staff_profile)
        deliveries = deliveries.filter(head_doctor=staff_profile)
    # Admins see everything (no additional filtering)
    
    # Filter by date range
    pregnancies_filtered = pregnancies.filter(conception_date__range=[date_from, date_to])
    appointments_filtered = appointments.filter(date__range=[date_from, date_to])
    health_records_filtered = health_records.filter(date_recorded__range=[date_from, date_to])
    deliveries_filtered = deliveries.filter(delivery_date__range=[date_from, date_to])
    
    # Calculate key metrics
    total_pregnancies = pregnancies.count()
    active_pregnancies = pregnancies.filter(status='active').count()
    completed_pregnancies = pregnancies.filter(status='completed').count()
    
    # Risk assessment stats
    high_risk = risk_assessments.filter(risk_level='high').count()
    moderate_risk = risk_assessments.filter(risk_level='moderate').count()
    low_risk = risk_assessments.filter(risk_level='low').count()
    
    # Appointment stats
    pending_appointments = appointments.filter(status='pending').count()
    scheduled_appointments = appointments.filter(status='scheduled').count()
    completed_appointments = appointments.filter(status='completed').count()
    cancelled_appointments = appointments.filter(status='cancelled').count()
    
    # Today's appointments
    today_appointments = appointments.filter(date=today).order_by('time')
    
    # Recent deliveries
    recent_deliveries = deliveries.order_by('-delivery_date')[:5]
    
    # Delivery outcomes
    safe_deliveries = deliveries.filter(delivery_status='safe').count()
    complicated_deliveries = deliveries.filter(delivery_status='complicated').count()
    
    # Chart data for pregnancies over time
    if filter_type == 'day':
        trunc_func = TruncDate
        date_format = '%Y-%m-%d'
    elif filter_type == 'week':
        trunc_func = TruncWeek
        date_format = '%Y-W%W'
    elif filter_type == 'month':
        trunc_func = TruncMonth
        date_format = '%Y-%m'
    else:  # year
        trunc_func = TruncYear
        date_format = '%Y'
    
    pregnancy_chart_data = list(pregnancies_filtered.annotate(
        period=trunc_func('conception_date')
    ).values('period').annotate(count=Count('id')).order_by('period'))
    
    appointment_chart_data = list(appointments_filtered.annotate(
        period=trunc_func('date')
    ).values('period').annotate(count=Count('id')).order_by('period'))
    
    # Recent high-risk cases
    recent_high_risk = risk_assessments.filter(
        risk_level='high'
    ).select_related('pregnancy__patient').order_by('-assessment_date')[:5]
    
    # Average vital signs (for mid wives and admins)
    avg_vitals = {}
    if staff_profile.staff_type in ['mid_wife', 'admin']:
        vitals_data = health_records_filtered.aggregate(
            avg_weight=Avg('weight'),
            avg_sugar=Avg('sugar_level'),
            avg_heart_rate=Avg('fetal_heart_rate')
        )
        avg_vitals = vitals_data
    
    # Medication trends
    recent_medications = Medication.objects.filter(
        start_date__range=[date_from, date_to]
    ).select_related('health_record__pregnancy__patient').order_by('-start_date')[:10]
    
    context = {
        'staff_profile': staff_profile,
        'filter_type': filter_type,
        'date_from': date_from,
        'date_to': date_to,
        'start_date': start_date,
        'end_date': end_date,
        
        # Key metrics
        'total_pregnancies': total_pregnancies,
        'active_pregnancies': active_pregnancies,
        'completed_pregnancies': completed_pregnancies,
        
        # Risk stats
        'high_risk': high_risk,
        'moderate_risk': moderate_risk,
        'low_risk': low_risk,
        'total_risk_assessments': high_risk + moderate_risk + low_risk,
        
        # Appointment stats
        'pending_appointments': pending_appointments,
        'scheduled_appointments': scheduled_appointments,
        'completed_appointments': completed_appointments,
        'cancelled_appointments': cancelled_appointments,
        'total_appointments': appointments.count(),
        
        # Today's data
        'today_appointments': today_appointments,
        'today_appointments_count': today_appointments.count(),
        
        # Deliveries
        'safe_deliveries': safe_deliveries,
        'complicated_deliveries': complicated_deliveries,
        'total_deliveries': safe_deliveries + complicated_deliveries,
        'recent_deliveries': recent_deliveries,
        
        # Charts data
        'pregnancy_chart_data': json.dumps(pregnancy_chart_data, default=str),
        'appointment_chart_data': json.dumps(appointment_chart_data, default=str),
        
        # Lists
        'recent_high_risk': recent_high_risk,
        'recent_medications': recent_medications,
        'avg_vitals': avg_vitals,
        
        # Percentages for progress bars
        'high_risk_percent': round((high_risk / max(high_risk + moderate_risk + low_risk, 1)) * 100, 1),
        'moderate_risk_percent': round((moderate_risk / max(high_risk + moderate_risk + low_risk, 1)) * 100, 1),
        'low_risk_percent': round((low_risk / max(high_risk + moderate_risk + low_risk, 1)) * 100, 1),
        
        'active_pregnancy_percent': round((active_pregnancies / max(total_pregnancies, 1)) * 100, 1),
        'completed_pregnancy_percent': round((completed_pregnancies / max(total_pregnancies, 1)) * 100, 1),
        
        'safe_delivery_percent': round((safe_deliveries / max(safe_deliveries + complicated_deliveries, 1)) * 100, 1),
        'complicated_delivery_percent': round((complicated_deliveries / max(safe_deliveries + complicated_deliveries, 1)) * 100, 1),
    }
    
    return render(request, 'staffDashboard.html', context)




@login_required
def dashboard_redirect(request):
    user = request.user

    if user.user_type == "staff":  
        return redirect("users:staff_dashboard")  # Replace with actual staff dashboard URL name
    elif user.user_type == "patient":
        return redirect("users:patient_dashboard")  # Replace with actual patient dashboard URL name

    # If user_type is not "Staff" or "Patient", log them out and send them to the login page
    return redirect("users:login")


# Staff Views
@login_required
def create_staff_form(request):
    return render(request, 'staff/create_staff.html')

@login_required
def create_staff(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        staff_type = request.POST.get('staff_type')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        user = CustomUser.objects.create_user(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            is_staff="True",
            user_type='staff'
        )

        StaffProfile.objects.create(
            user=user,
            staff_type=staff_type,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            address=address
        )

        messages.success(request, "Staff created successfully.")
        return redirect('users:list_staff')
    
    messages.error(request, "Invalid request method.")
    return redirect('users:create_staff_form')

@login_required
def list_staff(request):
    staff = StaffProfile.objects.all()
    return render(request, 'staff/staff_list.html', {'staff_list': staff})

@login_required
def staff_detail(request, staff_id):
    staff = get_object_or_404(StaffProfile, staff_id=staff_id)
    return render(request, 'staff/staff_detail.html', {'staff': staff})

@login_required
def update_staff_form(request, staff_id):
    staff = get_object_or_404(StaffProfile, staff_id=staff_id)
    return render(request, 'staff/update_staff.html', {'staff': staff})

@login_required
def update_staff(request, staff_id):
    staff = get_object_or_404(StaffProfile, staff_id=staff_id)
    if request.method == 'POST':
        first_name = request.POST.get('first_name', staff.first_name)
        last_name = request.POST.get('last_name', staff.last_name)
        phone = request.POST.get('phone', staff.phone)
        address = request.POST.get('address', staff.address)
        staff_type = request.POST.get('staff_type', staff.staff_type)

        with transaction.atomic():
            user = staff.user
            user.first_name = first_name
            user.last_name = last_name
            user.save()

            staff.first_name = first_name
            staff.last_name = last_name
            staff.phone = phone
            staff.address = address
            staff.staff_type = staff_type
            staff.save()

        messages.success(request, "Staff updated successfully.")
        return redirect('users:list_staff')
    
    messages.error(request, "Invalid request method.")
    return redirect('users:update_staff_form', staff_id=staff_id)

@login_required
def delete_staff(request, staff_id):
    staff = get_object_or_404(StaffProfile, staff_id=staff_id)
    staff.user.delete()
    messages.success(request, "Staff deleted successfully.")
    return redirect('users:list_staff')


# Patient Views
@login_required
def create_patient_form(request):
    return render(request, 'patients/create_patient.html')

@login_required
def create_patient(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        date_of_birth = request.POST.get('date_of_birth')
        phone = request.POST.get('phone')
        emergency_contact = request.POST.get('emergency_contact')
        address = request.POST.get('address')

        user = CustomUser.objects.create_user(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            user_type='patient'
        )

        Patient.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name,
            date_of_birth=date_of_birth,
            phone=phone,
            emergency_contact=emergency_contact,
            address=address
        )

        messages.success(request, "Patient created successfully.")
        return redirect('users:list_patients')
    
    messages.error(request, "Invalid request method.")
    return redirect('users:create_patient_form')

@login_required
def list_patients(request):
    patients = Patient.objects.all()
    return render(request, 'patients/patient_list.html', {'patient_list': patients})

@login_required
def patient_detail(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)
    return render(request, 'patients/patient_detail.html', {'patient': patient})

@login_required
def update_patient_form(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)
    return render(request, 'patients/update_patient.html', {'patient': patient})

@login_required
def update_patient(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)
    if request.method == 'POST':
        first_name = request.POST.get('first_name', patient.first_name)
        last_name = request.POST.get('last_name', patient.last_name)
        phone = request.POST.get('phone', patient.phone)
        address = request.POST.get('address', patient.address)
        emergency_contact = request.POST.get('emergency_contact', patient.emergency_contact)

        with transaction.atomic():
            user = patient.user
            user.first_name = first_name
            user.last_name = last_name
            user.save()

            patient.first_name = first_name
            patient.last_name = last_name
            patient.phone = phone
            patient.address = address
            patient.emergency_contact = emergency_contact
            patient.save()

        messages.success(request, "Patient updated successfully.")
        return redirect('users:list_patients')
    
    messages.error(request, "Invalid request method.")
    return redirect('users:update_patient_form', patient_id=patient_id)

@login_required
def delete_patient(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)
    patient.user.delete()
    messages.success(request, "Patient deleted successfully.")
    return redirect('users:list_patients')























































































































# # Staff Views
# def create_staff_form(request):
#     """
#     Renders an HTML form for creating a new staff member.
#     """
#     return render(request, 'staff/create_staff.html')



# def create_staff(request):
#     """
#     Handles the creation of a new staff member using a custom user model.
#     """
#     if request.method == 'POST':
#         username = request.POST.get('username')
#         password = request.POST.get('password')
#         user_type = 'staff'  # Setting user type to staff explicitly
#         staff_type = request.POST.get('staff_type')
#         first_name = request.POST.get('first_name')
#         last_name = request.POST.get('last_name')
#         phone = request.POST.get('phone')
#         address = request.POST.get('address')

#         # Create User
#         user = CustomUser.objects.create_user(
#             username=username, 
#             password=password, 
#             first_name=first_name, 
#             last_name=last_name, 
#             user_type=user_type
#         )

#         # Create Staff Profile
#         staff = StaffProfile.objects.create(
#             user=user, 
#             staff_type=staff_type, 
#             first_name=first_name, 
#             last_name=last_name, 
#             phone=phone, 
#             address=address
#         )

#         return JsonResponse({'message': 'Staff created successfully', 'staff_id': staff.staff_id})
#     return JsonResponse({'error': 'Invalid request method'}, status=400)




# def list_staff(request):
#     """
#     Lists all staff members and passes their data to an HTML template.
#     """
#     staff = StaffProfile.objects.all()
#     return render(request, 'staff/staff_list.html', {'staff': staff})






# def staff_detail(request, staff_id):
#     """
#     Retrieve the details of a staff member based on their staff_id and render an HTML template.
#     """
#     # Get the staff profile or return a 404 if not found
#     staff = get_object_or_404(StaffProfile, staff_id=staff_id)
    
#     # Pass the staff data to the template
#     context = {
#         'staff': staff,
#     }
#     return render(request, 'staff/staff_detail.html', context)



# def update_staff_form(request, staff_id):
#     """
#     Renders an HTML form for updating a staff member's details.
#     """
#     staff = get_object_or_404(StaffProfile, staff_id=staff_id)
#     return render(request, 'staff/update_staff.html', {'staff': staff})



# def update_staff(request, staff_id):
#     """
#     Updates a staff member's details and reflects changes in the linked CustomUser.
#     """
#     staff = get_object_or_404(StaffProfile, staff_id=staff_id)
#     if request.method == 'POST':
#         first_name = request.POST.get('first_name', staff.first_name)
#         last_name = request.POST.get('last_name', staff.last_name)
#         phone = request.POST.get('phone', staff.phone)
#         address = request.POST.get('address', staff.address)

#         # Using a transaction to ensure data consistency
#         with transaction.atomic():
#             # Update linked CustomUser
#             user = staff.user
#             user.first_name = first_name
#             user.last_name = last_name
#             user.save()

#             # Update StaffProfile
#             staff.first_name = first_name
#             staff.last_name = last_name
#             staff.phone = phone
#             staff.address = address
#             staff.save()

#         return JsonResponse({'message': 'Staff updated successfully'})

#     return JsonResponse({'error': 'Invalid request method'}, status=400)




# def delete_staff(request, staff_id):
#     """
#     Deletes a staff member along with the linked CustomUser.
#     """
#     staff = get_object_or_404(StaffProfile, staff_id=staff_id)

#     # Delete linked user and staff profile
#     user = staff.user
#     user.delete()

#     return JsonResponse({'message': 'Staff deleted successfully'})
















# def create_patient_form(request):
#     return render(request, 'patients/create_patient.html')


# # Create Patient
# def create_patient(request):
#     if request.method == 'POST':
#         username = request.POST.get('username')
#         password = request.POST.get('password')
#         user_type = 'patient'
#         first_name = request.POST.get('first_name')
#         last_name = request.POST.get('last_name')
#         date_of_birth = request.POST.get('date_of_birth')
#         phone = request.POST.get('phone')
#         emergency_contact = request.POST.get('emergency_contact')
#         address = request.POST.get('address')

#         # Create User
#         user = User.objects.create_user(
#             username=username,
#             password=password,
#             first_name=first_name,
#             last_name=last_name,
#             user_type=user_type
#         )

#         # Create Patient Profile
#         patient = Patient.objects.create(
#             user=user,
#             first_name=first_name,
#             last_name=last_name,
#             date_of_birth=date_of_birth,
#             phone=phone,
#             emergency_contact=emergency_contact,
#             address=address
#         )
#         return JsonResponse({'message': 'Patient created successfully', 'patient_id': patient.patient_id})
#     return JsonResponse({'error': 'Invalid request method'}, status=400)


# # List Patients
# def list_patients(request):
#     patients = Patient.objects.all()
#     return render(request, 'patients/patient_list.html', {'patients': patients})



# # Patient Detail View
# def patient_detail(request, patient_id):
#     patient = get_object_or_404(Patient, patient_id=patient_id)

#     context = {
#         'patient' : patient,
#     }
#     return render(request, 'patients/patient_detail.html', context)


# # Display Patient Update Form
# def update_patient_form(request, patient_id):
#     patient = get_object_or_404(Patient, patient_id=patient_id)
#     return render(request, 'patients/update_patient.html', {'patient': patient})

# # Update Patient
# def update_patient(request, patient_id):
#     patient = get_object_or_404(Patient, patient_id=patient_id)
#     if request.method == 'POST':
#         first_name = request.POST.get('first_name', patient.first_name)
#         last_name = request.POST.get('last_name', patient.last_name)
#         phone = request.POST.get('phone', patient.phone)
#         address = request.POST.get('address', patient.address)
#         emergency_contact = request.POST.get('emergency_contact', patient.emergency_contact)

#         # Using a transaction to ensure consistency
#         with transaction.atomic():
#             # Update linked CustomUser
#             user = patient.user
#             user.first_name = first_name
#             user.last_name = last_name
#             user.save()

#             # Update Patient Profile
#             patient.first_name = first_name
#             patient.last_name = last_name
#             patient.phone = phone
#             patient.address = address
#             patient.emergency_contact = emergency_contact
#             patient.save()

#         return JsonResponse({'message': 'Patient updated successfully'})

#     return JsonResponse({'error': 'Invalid request method'}, status=400)

# # Delete Patient
# def delete_patient(request, patient_id):
#     patient = get_object_or_404(Patient, patient_id=patient_id)
#     # Delete the associated CustomUser
#     patient.user.delete()
#     return JsonResponse({'message': 'Patient deleted successfully'})
