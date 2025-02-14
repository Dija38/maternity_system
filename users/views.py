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



# Patient Dashboard View
@login_required
def patient_dashboard(request):
    user = request.user
    if not hasattr(user, 'patient'):
        return render(request, 'errors/403.html', {'message': 'Access Denied: Only patients can view this page'})
    
    patient = user.patient
    active_pregnancy = Pregnancy.objects.filter(patient=patient, status='active').first()
    completed_pregnancies = Pregnancy.objects.filter(patient=patient, status='completed').count()
    
    # Health Trends
    weight_trends = MaternalHealthRecord.objects.filter(pregnancy=active_pregnancy).values('date_recorded').annotate(avg_weight=Avg('weight'))
    fetal_heart_rate_trends = MaternalHealthRecord.objects.filter(pregnancy=active_pregnancy).values('date_recorded').annotate(avg_heart_rate=Avg('fetal_heart_rate'))
    
    # Upcoming Appointments
    upcoming_appointments = Appointment.objects.filter(patient=patient, status='scheduled').order_by('date')[:5]
    
    context = {
        'active_pregnancy': active_pregnancy,
        'completed_pregnancies': completed_pregnancies,
        'weight_trends': json.dumps(list(weight_trends), cls=DjangoJSONEncoder),
        'fetal_heart_rate_trends': json.dumps(list(fetal_heart_rate_trends), cls=DjangoJSONEncoder),
        'upcoming_appointments': upcoming_appointments
    }
    return render(request, 'patientsDashboard.html', context)


@login_required
def staff_dashboard(request):
    user = request.user
    if not hasattr(user, 'staff_profile'):
        return render(request, 'errors/403.html', {'message': 'Access Denied: Only staff can view this page'})
    
    # Staff-specific analytics

    # appointment_stats = list(Appointment.objects.values('status').annotate(count=Count('id')))
    appointment_stats = list(Appointment.objects.filter(staff=user.staff_profile).values('status').annotate(count=Count('id')))
    pregnancy_stats = list(Pregnancy.objects.values('status').annotate(count=Count('id')))
    risk_distribution = list(RiskAssessment.objects.values('risk_level').annotate(count=Count('id')))
    
    # Recent data
    recent_appointments = Appointment.objects.filter(staff=user.staff_profile).order_by('-date')[:5]
    recent_deliveries = Pregnancy.objects.filter(status='completed').order_by('-due_date')[:5]
    

    # Convert QuerySets to JSON-safe strings
    context = {
        'appointment_stats_json': json.dumps(appointment_stats, cls=DjangoJSONEncoder),
        'risk_distribution_json': json.dumps(risk_distribution, cls=DjangoJSONEncoder),
        'appointment_stats': appointment_stats,
        'pregnancy_stats': pregnancy_stats,
        'risk_distribution': risk_distribution,
        'recent_appointments': recent_appointments,
        'recent_deliveries': recent_deliveries,
        'total_appointments': sum(stat['count'] for stat in appointment_stats),
        'active_pregnancies': sum(stat['count'] for stat in pregnancy_stats if stat['status'] == 'active'),
        'high_risk_count': sum(stat['count'] for stat in risk_distribution if stat['risk_level'] == 'high'),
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

        with transaction.atomic():
            user = staff.user
            user.first_name = first_name
            user.last_name = last_name
            user.save()

            staff.first_name = first_name
            staff.last_name = last_name
            staff.phone = phone
            staff.address = address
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
