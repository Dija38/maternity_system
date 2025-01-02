from django.shortcuts import get_object_or_404, redirect,render
from django.contrib.auth.models import User
from django.http import JsonResponse
from .models import StaffProfile, Patient,CustomUser
from django.db import transaction
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required



# Render the login page
def render_login_page(request):
    return render(request, 'login.html')  # Ensure the login.html template exists

# Patient Dashboard View
@login_required
def patient_dashboard(request):
    # Add any context you want to pass to the template
    return render(request, 'patients/dashboard.html')

# Staff Dashboard View
@login_required
def staff_dashboard(request):
    # Add any context you want to pass to the template
    return render(request, 'staff/dashboard.html')

# Handle login logic
def handle_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Authenticate the user
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # Log the user in
            login(request, user)

            # Redirect based on user type
            if user.user_type == 'patient':
                return redirect('patient_dashboard')  # Replace with your actual URL name
            elif user.user_type == 'staff':
                return redirect('staff_dashboard')  # Replace with your actual URL name
            else:
                messages.error(request, 'Invalid user type.')
                return redirect('login')
        else:
            messages.error(request, 'Invalid username or password.')
            return redirect('login')

    return redirect('login')











# Staff Views
def create_staff_form(request):
    """
    Renders an HTML form for creating a new staff member.
    """
    return render(request, 'staff/create_staff.html')



def create_staff(request):
    """
    Handles the creation of a new staff member using a custom user model.
    """
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user_type = 'staff'  # Setting user type to staff explicitly
        staff_type = request.POST.get('staff_type')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        # Create User
        user = CustomUser.objects.create_user(
            username=username, 
            password=password, 
            first_name=first_name, 
            last_name=last_name, 
            user_type=user_type
        )

        # Create Staff Profile
        staff = StaffProfile.objects.create(
            user=user, 
            staff_type=staff_type, 
            first_name=first_name, 
            last_name=last_name, 
            phone=phone, 
            address=address
        )

        return JsonResponse({'message': 'Staff created successfully', 'staff_id': staff.staff_id})
    return JsonResponse({'error': 'Invalid request method'}, status=400)




def list_staff(request):
    """
    Lists all staff members and passes their data to an HTML template.
    """
    staff = StaffProfile.objects.all()
    return render(request, 'staff/list_staff.html', {'staff': staff})






def staff_detail(request, staff_id):
    """
    Retrieve the details of a staff member based on their staff_id and render an HTML template.
    """
    # Get the staff profile or return a 404 if not found
    staff = get_object_or_404(StaffProfile, staff_id=staff_id)
    
    # Pass the staff data to the template
    context = {
        'staff': staff,
    }
    return render(request, 'staff/staff_detail.html', context)



def update_staff_form(request, staff_id):
    """
    Renders an HTML form for updating a staff member's details.
    """
    staff = get_object_or_404(StaffProfile, staff_id=staff_id)
    return render(request, 'staff/update_staff.html', {'staff': staff})



def update_staff(request, staff_id):
    """
    Updates a staff member's details and reflects changes in the linked CustomUser.
    """
    staff = get_object_or_404(StaffProfile, staff_id=staff_id)
    if request.method == 'POST':
        first_name = request.POST.get('first_name', staff.first_name)
        last_name = request.POST.get('last_name', staff.last_name)
        phone = request.POST.get('phone', staff.phone)
        address = request.POST.get('address', staff.address)

        # Using a transaction to ensure data consistency
        with transaction.atomic():
            # Update linked CustomUser
            user = staff.user
            user.first_name = first_name
            user.last_name = last_name
            user.save()

            # Update StaffProfile
            staff.first_name = first_name
            staff.last_name = last_name
            staff.phone = phone
            staff.address = address
            staff.save()

        return JsonResponse({'message': 'Staff updated successfully'})

    return JsonResponse({'error': 'Invalid request method'}, status=400)




def delete_staff(request, staff_id):
    """
    Deletes a staff member along with the linked CustomUser.
    """
    staff = get_object_or_404(StaffProfile, staff_id=staff_id)

    # Delete linked user and staff profile
    user = staff.user
    user.delete()

    return JsonResponse({'message': 'Staff deleted successfully'})
















def create_patient_form(request):
    return render(request, 'patients/create_patient.html')


# Create Patient
def create_patient(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user_type = 'patient'
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        date_of_birth = request.POST.get('date_of_birth')
        phone = request.POST.get('phone')
        emergency_contact = request.POST.get('emergency_contact')
        address = request.POST.get('address')

        # Create User
        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            user_type=user_type
        )

        # Create Patient Profile
        patient = Patient.objects.create(
            user=user,
            first_name=first_name,
            last_name=last_name,
            date_of_birth=date_of_birth,
            phone=phone,
            emergency_contact=emergency_contact,
            address=address
        )
        return JsonResponse({'message': 'Patient created successfully', 'patient_id': patient.patient_id})
    return JsonResponse({'error': 'Invalid request method'}, status=400)


# List Patients
def list_patients(request):
    patients = Patient.objects.all()
    return render(request, 'patients/list_patients.html', {'patients': patients})



# Patient Detail View
def patient_detail(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)

    context = {
        'patient' : patient,
    }
    return render(request, 'patients/patient_detail.html', context)


# Display Patient Update Form
def update_patient_form(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)
    return render(request, 'patients/update_patient.html', {'patient': patient})

# Update Patient
def update_patient(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)
    if request.method == 'POST':
        first_name = request.POST.get('first_name', patient.first_name)
        last_name = request.POST.get('last_name', patient.last_name)
        phone = request.POST.get('phone', patient.phone)
        address = request.POST.get('address', patient.address)
        emergency_contact = request.POST.get('emergency_contact', patient.emergency_contact)

        # Using a transaction to ensure consistency
        with transaction.atomic():
            # Update linked CustomUser
            user = patient.user
            user.first_name = first_name
            user.last_name = last_name
            user.save()

            # Update Patient Profile
            patient.first_name = first_name
            patient.last_name = last_name
            patient.phone = phone
            patient.address = address
            patient.emergency_contact = emergency_contact
            patient.save()

        return JsonResponse({'message': 'Patient updated successfully'})

    return JsonResponse({'error': 'Invalid request method'}, status=400)

# Delete Patient
def delete_patient(request, patient_id):
    patient = get_object_or_404(Patient, patient_id=patient_id)
    # Delete the associated CustomUser
    patient.user.delete()
    return JsonResponse({'message': 'Patient deleted successfully'})
