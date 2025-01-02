# from django.shortcuts import get_object_or_404
# from django.http import JsonResponse
# from .models import Pregnancy, Medication, RiskAssessment, Appointment

# # Pregnancy Views
# def create_pregnancy(request, patient_id):
#     if request.method == 'POST':
#         conception_date = request.POST.get('conception_date')
#         pregnancy = Pregnancy.objects.create(
#             patient_id=patient_id,
#             conception_date=conception_date
#         )
#         return JsonResponse({'message': 'Pregnancy created successfully', 'pregnancy_id': pregnancy.id})

# def list_pregnancies(request, patient_id):
#     pregnancies = Pregnancy.objects.filter(patient_id=patient_id).values()
#     return JsonResponse(list(pregnancies), safe=False)

# def update_pregnancy(request, pregnancy_id):
#     pregnancy = get_object_or_404(Pregnancy, id=pregnancy_id)
#     if request.method == 'POST':
#         pregnancy.delivery_status = request.POST.get('delivery_status', pregnancy.delivery_status)
#         pregnancy.save()
#         return JsonResponse({'message': 'Pregnancy updated successfully'})

# def delete_pregnancy(request, pregnancy_id):
#     pregnancy = get_object_or_404(Pregnancy, id=pregnancy_id)
#     pregnancy.delete()
#     return JsonResponse({'message': 'Pregnancy deleted successfully'})












# # Create a medication for a pregnancy
# def create_medication(request, pregnancy_id):
#     if request.method == 'POST':
#         name = request.POST.get('name')
#         dosage = request.POST.get('dosage')
#         instructions = request.POST.get('instructions')
#         start_date = request.POST.get('start_date')
#         end_date = request.POST.get('end_date')
#         prescribed_by_id = request.POST.get('prescribed_by')

#         medication = Medication.objects.create(
#             pregnancy_id=pregnancy_id,
#             name=name,
#             dosage=dosage,
#             instructions=instructions,
#             start_date=start_date,
#             end_date=end_date,
#             prescribed_by_id=prescribed_by_id
#         )
#         return JsonResponse({'message': 'Medication created successfully', 'medication_id': medication.id})

# # List medications for a specific pregnancy
# def list_medications(request, pregnancy_id):
#     medications = Medication.objects.filter(pregnancy_id=pregnancy_id).values()
#     return JsonResponse(list(medications), safe=False)

# # Update a medication
# def update_medication(request, medication_id):
#     medication = get_object_or_404(Medication, id=medication_id)
#     if request.method == 'POST':
#         medication.dosage = request.POST.get('dosage', medication.dosage)
#         medication.instructions = request.POST.get('instructions', medication.instructions)
#         medication.end_date = request.POST.get('end_date', medication.end_date)
#         medication.save()
#         return JsonResponse({'message': 'Medication updated successfully'})

# # Delete a medication
# def delete_medication(request, medication_id):
#     medication = get_object_or_404(Medication, id=medication_id)
#     medication.delete()
#     return JsonResponse({'message': 'Medication deleted successfully'})


















# # Create or update a risk assessment for a pregnancy
# def create_or_update_risk_assessment(request, pregnancy_id):
#     if request.method == 'POST':
#         risk_level = request.POST.get('risk_level')
#         notes = request.POST.get('notes')
#         assessed_by_id = request.POST.get('assessed_by')

#         # Check if a risk assessment already exists for this pregnancy
#         risk_assessment, created = RiskAssessment.objects.update_or_create(
#             pregnancy_id=pregnancy_id,
#             defaults={
#                 'risk_level': risk_level,
#                 'notes': notes,
#                 'assessed_by_id': assessed_by_id
#             }
#         )
#         if created:
#             message = 'Risk assessment created successfully'
#         else:
#             message = 'Risk assessment updated successfully'
#         return JsonResponse({'message': message, 'risk_assessment_id': risk_assessment.id})

# # View the risk assessment for a pregnancy
# def view_risk_assessment(request, pregnancy_id):
#     risk_assessment = get_object_or_404(RiskAssessment, pregnancy_id=pregnancy_id)
#     return JsonResponse({
#         'risk_level': risk_assessment.risk_level,
#         'notes': risk_assessment.notes,
#         'assessed_by': risk_assessment.assessed_by_id,
#         'assessment_date': risk_assessment.assessment_date
#     })
















# # Create an appointment for a patient
# def create_appointment(request, patient_id):
#     if request.method == 'POST':
#         staff_id = request.POST.get('staff')
#         date = request.POST.get('date')
#         time = request.POST.get('time')
#         reason_for_visit = request.POST.get('reason_for_visit')

#         appointment = Appointment.objects.create(
#             patient_id=patient_id,
#             staff_id=staff_id,
#             date=date,
#             time=time,
#             reason_for_visit=reason_for_visit,
#             status='scheduled'
#         )
#         return JsonResponse({'message': 'Appointment created successfully', 'appointment_id': appointment.id})

# # List appointments for a patient
# def list_appointments(request, patient_id):
#     appointments = Appointment.objects.filter(patient_id=patient_id).values()
#     return JsonResponse(list(appointments), safe=False)

# # Update an appointment
# def update_appointment(request, appointment_id):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
#     if request.method == 'POST':
#         appointment.date = request.POST.get('date', appointment.date)
#         appointment.time = request.POST.get('time', appointment.time)
#         appointment.reason_for_visit = request.POST.get('reason_for_visit', appointment.reason_for_visit)
#         appointment.status = request.POST.get('status', appointment.status)
#         appointment.save()
#         return JsonResponse({'message': 'Appointment updated successfully'})

# # Delete an appointment
# def delete_appointment(request, appointment_id):
#     appointment = get_object_or_404(Appointment, id=appointment_id)
#     appointment.delete()
#     return JsonResponse({'message': 'Appointment deleted successfully'})


from pyexpat.errors import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden, JsonResponse
from django.contrib.auth.decorators import login_required

from users.models import Patient, StaffProfile
from .models import Appointment, Pregnancy, MaternalHealthRecord, Medication, RiskAssessment, Delivery

# 1. Render Create Forms
def create_pregnancy_page(request):
    return render(request, 'create_pregnancy.html')

def create_maternal_health_record_page(request):
    return render(request, 'create_maternal_health_record.html')

def create_medication_page(request):
    return render(request, 'create_medication.html')

def create_risk_assessment_page(request):
    return render(request, 'create_risk_assessment.html')

def create_delivery_page(request):
    return render(request, 'create_delivery.html')

# 2. Creation Logic
def create_pregnancy(request):
    if request.method == 'POST':
        patient_id = request.POST.get('patient_id')
        conception_date = request.POST.get('conception_date')
        pregnancy = Pregnancy.objects.create(
            patient_id=patient_id,
            conception_date=conception_date
        )
        return redirect('pregnancy_list')
    return HttpResponseForbidden()

def create_maternal_health_record(request):
    if request.method == 'POST':
        pregnancy_id = request.POST.get('pregnancy_id')
        weight = request.POST.get('weight')
        blood_pressure = request.POST.get('blood_pressure')
        sugar_level = request.POST.get('sugar_level')
        fetal_heart_rate = request.POST.get('fetal_heart_rate')
        notes = request.POST.get('notes')
        MaternalHealthRecord.objects.create(
            pregnancy_id=pregnancy_id,
            weight=weight,
            blood_pressure=blood_pressure,
            sugar_level=sugar_level,
            fetal_heart_rate=fetal_heart_rate,
            notes=notes
        )
        return redirect('maternal_health_record_list')
    return HttpResponseForbidden()

def create_medication(request):
    if request.method == 'POST':
        pregnancy_id = request.POST.get('pregnancy_id')
        prescribed_by_id = request.POST.get('prescribed_by_id')
        name = request.POST.get('name')
        dosage = request.POST.get('dosage')
        instructions = request.POST.get('instructions')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        Medication.objects.create(
            pregnancy_id=pregnancy_id,
            prescribed_by_id=prescribed_by_id,
            name=name,
            dosage=dosage,
            instructions=instructions,
            start_date=start_date,
            end_date=end_date
        )
        return redirect('medication_list')
    return HttpResponseForbidden()

def create_risk_assessment(request):
    if request.method == 'POST':
        pregnancy_id = request.POST.get('pregnancy_id')
        risk_level = request.POST.get('risk_level')
        assessed_by_id = request.POST.get('assessed_by_id')
        notes = request.POST.get('notes')
        RiskAssessment.objects.create(
            pregnancy_id=pregnancy_id,
            risk_level=risk_level,
            assessed_by_id=assessed_by_id,
            notes=notes
        )
        return redirect('risk_assessment_list')
    return HttpResponseForbidden()

def create_delivery(request):
    if request.method == 'POST':
        pregnancy_id = request.POST.get('pregnancy_id')
        delivery_date = request.POST.get('delivery_date')
        delivery_status = request.POST.get('delivery_status')
        mother_status = request.POST.get('mother_status')
        child_status = request.POST.get('child_status')
        head_doctor_id = request.POST.get('head_doctor_id')
        Delivery.objects.create(
            pregnancy_id=pregnancy_id,
            delivery_date=delivery_date,
            delivery_status=delivery_status,
            mother_status=mother_status,
            child_status=child_status,
            head_doctor_id=head_doctor_id
        )
        return redirect('delivery_list')
    return HttpResponseForbidden()

# 3. Render Update Forms
def update_pregnancy_page(request, pk):
    pregnancy = get_object_or_404(Pregnancy, pk=pk)
    return render(request, 'update_pregnancy.html', {'pregnancy': pregnancy})

def update_maternal_health_record_page(request, pk):
    record = get_object_or_404(MaternalHealthRecord, pk=pk)
    return render(request, 'update_maternal_health_record.html', {'record': record})

def update_medication_page(request, pk):
    medication = get_object_or_404(Medication, pk=pk)
    return render(request, 'update_medication.html', {'medication': medication})

def update_risk_assessment_page(request, pk):
    assessment = get_object_or_404(RiskAssessment, pk=pk)
    return render(request, 'update_risk_assessment.html', {'assessment': assessment})

def update_delivery_page(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    return render(request, 'update_delivery.html', {'delivery': delivery})

# 4. Update Logic
def update_pregnancy(request, pk):
    pregnancy = get_object_or_404(Pregnancy, pk=pk)
    if request.method == 'POST':
        pregnancy.conception_date = request.POST.get('conception_date', pregnancy.conception_date)
        pregnancy.save()
        return redirect('pregnancy_list')
    return HttpResponseForbidden()

def update_maternal_health_record(request, pk):
    record = get_object_or_404(MaternalHealthRecord, pk=pk)
    if request.method == 'POST':
        record.weight = request.POST.get('weight', record.weight)
        record.blood_pressure = request.POST.get('blood_pressure',record.blood_pressure)
        record.sugar_level = request.POST.get('sugar_level',record.sugar_level)
        record.fetal_heart_rate = request.POST.get('fetal_heart_rate',record.fetal_heart_rate)
        record.notes = request.POST.get('notes',record.notes)
        record.save()
        return redirect('maternal_health_record_list')
    return HttpResponseForbidden()

def update_medication(request, pk):
    medication = get_object_or_404(Medication, pk=pk)
    if request.user.staffprofile != medication.prescribed_by:
        return HttpResponseForbidden()
    if request.method == 'POST':
        medication.name = request.POST.get('name',medication.name)
        medication.dosage = request.POST.get('dosage',medication.dosage)
        medication.instructions = request.POST.get('instructions',medication.instructions)
        medication.start_date = request.POST.get('start_date',medication.start_date)
        medication.end_date = request.POST.get('end_date',medication.end_date)
        medication.save()
        return redirect('medication_list')
    return HttpResponseForbidden()

def update_risk_assessment(request, pk):
    assessment = get_object_or_404(RiskAssessment, pk=pk)
    if request.method == 'POST':
        assessment.risk_level = request.POST.get('risk_level',assessment.risk_level)
        assessment.notes = request.POST.get('notes',assessment.notes)
        assessment.save()
        return redirect('risk_assessment_list')
    return HttpResponseForbidden()

def update_delivery(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    if request.method == 'POST':
        delivery.delivery_date = request.POST.get('delivery_date',delivery.delivery_date)
        delivery.delivery_status = request.POST.get('delivery_status',delivery.delivery_status)
        delivery.mother_status = request.POST.get('mother_status',delivery.mother_status)
        delivery.child_status = request.POST.get('child_status',delivery.child_status)
        delivery.save()
        return redirect('delivery_list')
    return HttpResponseForbidden()

# 5. List Records
def list_pregnancies(request):
    pregnancies = Pregnancy.objects.all()
    return render(request, 'pregnancy_list.html', {'pregnancies': pregnancies})

def list_maternal_health_records(request):
    records = MaternalHealthRecord.objects.all()
    return render(request, 'maternal_health_record_list.html', {'records': records})

def list_medications(request):
    medications = Medication.objects.all()
    return render(request, 'medication_list.html', {'medications': medications})

def list_risk_assessments(request):
    assessments = RiskAssessment.objects.all()
    return render(request, 'risk_assessment_list.html', {'assessments': assessments})

def list_deliveries(request):
    deliveries = Delivery.objects.all()
    return render(request, 'delivery_list.html', {'deliveries': deliveries})

# 6. Detail View
def detail_pregnancy(request, pk):
    pregnancy = get_object_or_404(Pregnancy, pk=pk)
    return render(request, 'pregnancy_detail.html', {'pregnancy': pregnancy})

def detail_maternal_health_record(request, pk):
    record = get_object_or_404(MaternalHealthRecord, pk=pk)
    return render(request, 'maternal_health_record_detail.html', {'record': record})

def detail_medication(request, pk):
    medication = get_object_or_404(Medication, pk=pk)
    return render(request, 'medication_detail.html', {'medication': medication})

def detail_risk_assessment(request, pk):
    assessment = get_object_or_404(RiskAssessment, pk=pk)
    return render(request, 'risk_assessment_detail.html', {'assessment': assessment})

def detail_delivery(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    return render(request, 'delivery_detail.html', {'delivery': delivery})

# 7. Delete Record
def delete_pregnancy(request, pk):
    pregnancy = get_object_or_404(Pregnancy, pk=pk)
    pregnancy.delete()
    return redirect('pregnancy_list')

def delete_maternal_health_record(request, pk):
    record = get_object_or_404(MaternalHealthRecord, pk=pk)
    record.delete()
    return redirect('maternal_health_record_list')

def delete_medication(request, pk):
    medication = get_object_or_404(Medication, pk=pk)
    medication.delete()
    return redirect('medication_list')

def delete_risk_assessment(request, pk):
    assessment = get_object_or_404(RiskAssessment, pk=pk)
    assessment.delete()
    return redirect('risk_assessment_list')

def delete_delivery(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    delivery.delete()
    return redirect('delivery_list')



@login_required
def create_appointment(request):
    user = request.user
    data = request.POST

    try:
        # Determine the patient and staff based on the logged-in user's type
        if user.user_type == 'staff':
            staff = StaffProfile.objects.get(user=user)  # Extract staff profile linked to the logged-in user
            patient = Patient.objects.get(pk=data['patient_id'])  # Patient ID is provided in the POST data
        elif user.user_type == 'patient':
            patient = Patient.objects.get(user=user)  # Extract patient profile linked to the logged-in user
            staff = StaffProfile.objects.get(pk=data['staff_id'])  # Staff ID is provided in the POST data
        else:
            return JsonResponse({'error': 'Invalid user type'}, status=400)

        # Determine the appointment status
        appointment_status = 'scheduled' if user.user_type == 'staff' else 'pending'

        # Create the Appointment
        appointment = Appointment.objects.create(
            patient=patient,
            staff=staff,
            date=data['date'],
            time=data['time'],
            reason_for_visit=data['reason_for_visit'],
            status=appointment_status,
            created_by=user  # Reference to the logged-in user
        )

        return JsonResponse({'message': 'Appointment created successfully', 'appointment_id': appointment.id})

    except Patient.DoesNotExist:
        return JsonResponse({'error': 'Invalid patient ID'}, status=404)
    except StaffProfile.DoesNotExist:
        return JsonResponse({'error': 'Invalid staff ID'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@login_required
def render_appointment_form(request):
    return render(request, 'appointments/create_appointment_form.html', {'user_type': request.user.user_type})


@login_required
def update_appointment_status(request, appointment_id):
    # Ensure the user is a staff member
    if request.user.user_type != 'staff':
        messages.error(request, "Only staff can update the appointment status.")
        return redirect('some_error_page')  # Redirect to an error page or appropriate location
    
    try:
        appointment = Appointment.objects.get(id=appointment_id)
    except Appointment.DoesNotExist:
        messages.error(request, "Appointment not found.")
        return redirect('appointments_list')  # Redirect to the appointment list page
    
    # Ensure the logged-in staff member is associated with this appointment
    try:
        staff_profile = StaffProfile.objects.get(user=request.user)
    except StaffProfile.DoesNotExist:
        messages.error(request, "Staff profile not found.")
        return redirect('appointments_list')  # Redirect to the appointment list page
    
    if appointment.staff != staff_profile:
        messages.error(request, "You are not authorized to update this appointment.")
        return redirect('appointments_list')  # Redirect to the appointment list page
    
    # Process the update if the user is authorized
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['scheduled', 'completed', 'cancelled', 'pending']:
            appointment.status = new_status
            appointment.save()
            messages.success(request, "Appointment status updated successfully.")
        else:
            messages.error(request, "Invalid status.")
    
    return redirect('appointments_list')  # Redirect back to the appointments list or details page



@login_required
def update_appointment_body(request, appointment_id):
    try:
        appointment = Appointment.objects.get(id=appointment_id)
    except Appointment.DoesNotExist:
        messages.error(request, "Appointment not found.")
        return redirect('appointments_list')  # Redirect to the appointment list page
    
    # Ensure the logged-in user is the one who created the appointment
    if appointment.created_by.user != request.user:
        messages.error(request, "You are not authorized to update this appointment.")
        return redirect('appointments_list')  # Redirect to the appointment list page
    
    # Ensure the appointment status is either 'scheduled', 'completed', or 'cancelled'
    if appointment.status in ['completed', 'cancelled']:
        messages.error(request, "You cannot update an appointment that is completed or cancelled.")
        return redirect('appointments_list')  # Redirect to the appointment list page
    
    # Process the update if the status allows
    if request.method == 'POST':
        new_reason_for_visit = request.POST.get('reason_for_visit')
        new_date = request.POST.get('date')
        new_time = request.POST.get('time')
        
        if new_reason_for_visit:
            appointment.reason_for_visit = new_reason_for_visit
        if new_date:
            appointment.date = new_date
        if new_time:
            appointment.time = new_time
        
        appointment.save()
        messages.success(request, "Appointment body updated successfully.")
    
    return redirect('appointments_list')  # Redirect back to the appointments list or details page


@login_required
def render_appointment_update(request, appointment_id):
    try:
        appointment = Appointment.objects.get(id=appointment_id)
    except Appointment.DoesNotExist:
        messages.error(request, "Appointment not found.")
        return redirect('appointments_list')  # Redirect to the appointment list page
    
    # Get the user type
    user_type = request.user.user_type  # Assuming user_type is stored in your CustomUser model
    
    # Pass the user type and appointment data to the template
    context = {
        'user_type': user_type,
        'appointment': appointment,
    }
    
    return render(request, 'appointments/update_appointment.html', context)



@login_required
def get_all_attendance(request):
    # Filter appointments that are completed (attended)
    appointments = Appointment.objects.filter(status='completed')
    
    context = {
        'appointments': appointments,
    }
    
    return render(request, 'appointments/all_attendance.html', context)



@login_required
def get_appointment_details(request, appointment_id):
    # Retrieve the appointment by ID or return a 404 error if not found
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    context = {
        'appointment': appointment,
    }
    
    return render(request, 'appointments/appointment_details.html', context)



@login_required
def delete_appointment(request, appointment_id):
    # Retrieve the appointment by ID or return a 404 error if not found
    appointment = get_object_or_404(Appointment, id=appointment_id)

    # Check if the logged-in user is allowed to delete the appointment
    # Only allow the user to delete the appointment if they are the creator or if they are staff
    if request.user != appointment.created_by.user:
        return HttpResponseForbidden("You are not authorized to delete this appointment.")

    # Check if the appointment status is not 'completed' or 'cancelled' before deletion
    if appointment.status in ['completed', 'cancelled']:
        return HttpResponseForbidden("You cannot delete this appointment as it is completed or cancelled.")

    # Proceed with deleting the appointment
    appointment.delete()

    # Redirect to a success page or appointment list after deletion
    return redirect('appointments_list')  # Change 'appointments_list' to the appropriate view name
