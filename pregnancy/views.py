# from datetime import timedelta, timezone
from django.utils import timezone
from pyexpat.errors import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden, JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from users.models import Patient, StaffProfile
from .models import Appointment, Pregnancy, MaternalHealthRecord, Medication, RiskAssessment, Delivery
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils.timezone import now
from django.contrib.auth.decorators import login_required
from .models import Appointment, Patient, StaffProfile
from datetime import date, datetime
from django.utils.timezone import now, is_aware, make_aware



@login_required
def list_pregnancies(request):
    pregnancies = Pregnancy.objects.all()
    return render(request, 'pregnancy/pregnancy_list.html', {'pregnancies': pregnancies})

@login_required
def create_pregnancy_page(request):
    return render(request, 'pregnancy/create_pregnancy.html')

@login_required
def update_pregnancy_page(request, pk):
    pregnancy = get_object_or_404(Pregnancy, pk=pk)
    risk_assessment = getattr(pregnancy, 'risk_assessment', None)
    return render(request, 'pregnancy/update_pregnancy.html', {'pregnancy': pregnancy, 'risk_assessment': risk_assessment})

# @login_required
# def create_pregnancy(request):
#     if request.method == 'POST':
#         patient_id = request.POST.get('patient_id')
#         conception_date = request.POST.get('conception_date')
#         risk_level = request.POST.get('risk_level')
#         risk_notes = request.POST.get('risk_notes')
        
#         patient = get_object_or_404(Patient, patient_id=patient_id)
#         staff = get_object_or_404(StaffProfile, user=request.user)


#         conception_date_st = datetime.strptime(conception_date, "%Y-%m-%d").date()  # Convert string to date

#         if conception_date_st > date.today():
#             messages.error(request, "Conception date must be today or in the past.")
#             return redirect('pregnancy:create_pregnancy_page')
        
#         patient_check = Patient.objects.filter(patient_id=patient_id).exists()
#         if not patient_check:
#             messages.error(request, "No Patient With That ID")
#             return redirect('pregnancy:create_pregnancy_page')

#         active_pregnancy = Pregnancy.objects.filter(patient=patient, status='active')
#         if(active_pregnancy):
#             messages.error(request, "Patient Has Active Pregnancy")

#         else:


#             pregnancy = Pregnancy.objects.create(
#                 patient=patient,
#                 conception_date=conception_date
#             )
            
#             RiskAssessment.objects.create(
#                 pregnancy=pregnancy,
#                 risk_level=risk_level,
#                 assessed_by=staff,
#                 notes=risk_notes
#             )
            
#             messages.success(request, "Pregnancy and Risk Assessment created successfully.")
#             return redirect('pregnancy:pregnancy_list')
#     return redirect('pregnancy:create_pregnancy_page')



@login_required
def create_pregnancy(request):
    if request.method == 'POST':
        patient_id = request.POST.get('patient_id')
        conception_date = request.POST.get('conception_date')
        risk_level = request.POST.get('risk_level')
        risk_notes = request.POST.get('risk_notes')

        # Check if patient exists
        patient_check = Patient.objects.filter(patient_id=patient_id).exists()
        if not patient_check:  # Corrected condition
            messages.error(request, "No Patient With That ID")
            return redirect('pregnancy:create_pregnancy_page')

        # Fetch patient and staff
        patient = get_object_or_404(Patient, patient_id=patient_id)
        staff = get_object_or_404(StaffProfile, user=request.user)

        # Convert conception_date to date object
        conception_date_st = datetime.strptime(conception_date, "%Y-%m-%d").date()

        if conception_date_st > date.today():
            messages.error(request, "Conception date must be today or in the past.")
            return redirect('pregnancy:create_pregnancy_page')

        # Check for active pregnancy
        active_pregnancy = Pregnancy.objects.filter(patient=patient, status='active').exists()
        if active_pregnancy:
            messages.error(request, "Patient Has Active Pregnancy")
            return redirect('pregnancy:create_pregnancy_page')

        # Create pregnancy and risk assessment
        pregnancy = Pregnancy.objects.create(
            patient=patient,
            conception_date=conception_date_st
        )

        RiskAssessment.objects.create(
            pregnancy=pregnancy,
            risk_level=risk_level,
            assessed_by=staff,
            notes=risk_notes
        )

        messages.success(request, "Pregnancy and Risk Assessment created successfully.")
        return redirect('pregnancy:pregnancy_list')

    return redirect('pregnancy:create_pregnancy_page')


@login_required
def update_pregnancy(request, pk):
    pregnancy = get_object_or_404(Pregnancy, pk=pk)
    risk_assessment = getattr(pregnancy, 'risk_assessment', None)
    
    if request.method == 'POST':
        conception_date_str = request.POST.get('conception_date', str(pregnancy.conception_date))
        conception_date = datetime.strptime(conception_date_str, "%Y-%m-%d").date()
        
        if conception_date > date.today():
            messages.error(request, "Conception date cannot be in the future.")
            return redirect('pregnancy:update_pregnancy_page', pk=pk)
        
        pregnancy.conception_date = conception_date
        pregnancy.status = request.POST.get('status', pregnancy.status)
        pregnancy.save()
        
        if risk_assessment:
            risk_assessment.risk_level = request.POST.get('risk_level', risk_assessment.risk_level)
            risk_assessment.notes = request.POST.get('risk_notes', risk_assessment.notes)
            risk_assessment.save()
        
        messages.success(request, "Pregnancy and Risk Assessment updated successfully.")
        return redirect('pregnancy:pregnancy_list')
    
    return render(request, 'pregnancy:update_pregnancy', {'pregnancy': pregnancy, 'risk_assessment': risk_assessment})

@login_required
def delete_pregnancy(request, pk):
    pregnancy = get_object_or_404(Pregnancy, pk=pk)
    pregnancy.delete()
    messages.success(request, "Pregnancy record deleted successfully.")
    return redirect('pregnancy:pregnancy_list')


@login_required
def list_maternal_health_records(request):
    records = MaternalHealthRecord.objects.all()
    return render(request, 'maternal_health_record/health_record_list.html', {'records': records})

@login_required
def create_maternal_health_page(request):
    return render(request, 'maternal_health_record/create_health_record.html')

@login_required
def update_maternal_health_page(request, pk):
    record = get_object_or_404(MaternalHealthRecord, pk=pk)
    medications = record.medications.all()
    return render(request, 'maternal_health_record/update_health_record.html', {'record': record, 'medications': medications})



@login_required
def create_maternal_health(request):
    if request.method == 'POST':
        pregnancy_id = request.POST.get('pregnancy_id')
        weight = request.POST.get('weight')
        blood_pressure = request.POST.get('blood_pressure')
        sugar_level = request.POST.get('sugar_level')
        fetal_heart_rate = request.POST.get('fetal_heart_rate')
        test_report = request.FILES.get('test_report')
        notes = request.POST.get('notes')
        staff = get_object_or_404(StaffProfile, user=request.user)
        
        pregnancy = get_object_or_404(Pregnancy, pregnancy_id=pregnancy_id)

        if Pregnancy.objects.filter(pregnancy_id=pregnancy_id, status='completed').exists():
            messages.error(request, "Patient has completed pregnancy.")
            return redirect('pregnancy:create_maternal_health_record_page')
        
        # Validate all medications before saving anything
        medication_names = request.POST.getlist('medication_name[]')
        medication_dosages = request.POST.getlist('medication_dosage[]')
        medication_instructions = request.POST.getlist('medication_instructions[]')
        medication_start_dates = request.POST.getlist('medication_start_date[]')
        medication_end_dates = request.POST.getlist('medication_end_date[]')
        
        medications = []
        today = date.today()
        
        for i in range(len(medication_names)):
            if medication_names[i]:  # Ensure at least a name is provided
                try:
                    start_date = datetime.strptime(medication_start_dates[i], "%Y-%m-%d").date()
                    end_date = datetime.strptime(medication_end_dates[i], "%Y-%m-%d").date()
                    
                    if start_date < today:
                        messages.error(request, "Medication start date cannot be in the past.")
                        return redirect('pregnancy:create_maternal_health_record_page')
                    
                    if start_date > end_date:
                        messages.error(request, "Medication start date should not be after the end date.")
                        return redirect('pregnancy:create_maternal_health_record_page')
                    
                    medications.append(Medication(
                        health_record=None,  # Temporarily set to None, will be assigned after validation
                        prescribed_by=staff,
                        name=medication_names[i],
                        dosage=medication_dosages[i],
                        instructions=medication_instructions[i],
                        start_date=start_date,
                        end_date=end_date
                    ))
                except ValueError:
                    messages.error(request, "Invalid date format for medication.")
                    return redirect('pregnancy:create_maternal_health_record_page')
        
        # If all validations pass, create the health record first
        health_record = MaternalHealthRecord.objects.create(
            pregnancy=pregnancy,
            assessed_by=staff,
            weight=weight,
            blood_pressure=blood_pressure,
            sugar_level=sugar_level,
            fetal_heart_rate=fetal_heart_rate,
            test_report=test_report,
            notes=notes
        )
        
        # Assign health_record to each medication and save them
        for medication in medications:
            medication.health_record = health_record
            medication.save()
        
        messages.success(request, "Maternal health record and medications created successfully.")
        return redirect('pregnancy:maternal_health_record_list')
    return redirect('pregnancy:create_maternal_health_record_page')



@login_required
def update_maternal_health(request, pk):
    record = get_object_or_404(MaternalHealthRecord, pk=pk)
    medications = record.medications.all()
    
    if request.method == 'POST':
        record.weight = request.POST.get('weight', record.weight)
        record.blood_pressure = request.POST.get('blood_pressure', record.blood_pressure)
        record.sugar_level = request.POST.get('sugar_level', record.sugar_level)
        record.fetal_heart_rate = request.POST.get('fetal_heart_rate', record.fetal_heart_rate)
        record.notes = request.POST.get('notes', record.notes)
        record.save()
        
        medication_names = request.POST.getlist('medication_name[]')
        medication_dosages = request.POST.getlist('medication_dosage[]')
        medication_instructions = request.POST.getlist('medication_instructions[]')
        medication_start_dates = request.POST.getlist('medication_start_date[]')
        medication_end_dates = request.POST.getlist('medication_end_date[]')
        
        today = date.today()
        for i in range(len(medication_names)):
            if medication_names[i]:  # Ensure at least a name is provided
                try:
                    start_date = datetime.strptime(medication_start_dates[i], "%Y-%m-%d").date()
                    end_date = datetime.strptime(medication_end_dates[i], "%Y-%m-%d").date()
                    
                    if start_date < today:
                        messages.error(request, "Medication start date cannot be in the past.")
                        return redirect('pregnancy:update_maternal_health_record_page', pk=pk)
                    
                    if start_date > end_date:
                        messages.error(request, "Medication start date should not be after the end date.")
                        return redirect('pregnancy:update_maternal_health_record_page', pk=pk)
                    
                    medication, created = Medication.objects.update_or_create(
                        health_record=record,
                        name=medication_names[i],
                        defaults={
                            'prescribed_by': record.assessed_by,
                            'dosage': medication_dosages[i],
                            'instructions': medication_instructions[i],
                            'start_date': start_date,
                            'end_date': end_date
                        }
                    )
                except ValueError:
                    messages.error(request, "Invalid date format for medication.")
                    return redirect('pregnancy:update_maternal_health_record_page', pk=pk)
        
        messages.success(request, "Maternal health record and medications updated successfully.")
        return redirect('pregnancy:maternal_health_record_list')
    
    return render(request, 'maternal_health/update_health_record.html', {'record': record, 'medications': medications})

@login_required
def delete_maternal_health_record(request, pk):
    record = get_object_or_404(MaternalHealthRecord, pk=pk)
    record.delete()
    messages.success(request, "Maternal health record and associated medications deleted successfully.")
    return redirect('pregnancy:maternal_health_record_list')


@login_required
def list_deliveries(request):
    deliveries = Delivery.objects.all()
    return render(request, 'delivery/delivery_list.html', {'deliveries': deliveries})

@login_required
def create_delivery_page(request):
    return render(request, 'delivery/create_delivery.html')

@login_required
def update_delivery_page(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    return render(request, 'delivery/update_delivery.html', {'delivery': delivery})

@login_required
def create_delivery(request):
    if request.method == 'POST':
        pregnancy_id = request.POST.get('pregnancy_id')
        delivery_date = request.POST.get('delivery_date')
        delivery_status = request.POST.get('delivery_status')
        mother_status = request.POST.get('mother_status')
        child_status = request.POST.get('child_status')
        pregnancy_status = request.POST.get('pregnancy_status')
        notes = request.POST.get('notes')
        staff = get_object_or_404(StaffProfile, user=request.user)
        
        pregnancy = get_object_or_404(Pregnancy, pregnancy_id=pregnancy_id)
        
                
        active_pregnancy = Pregnancy.objects.filter(pregnancy_id=pregnancy_id, status='completed')
        if(active_pregnancy):
            messages.error(request, "Patient Has Completed Pregnancy")
            return redirect('pregnancy:create_delivery_page')

        ext_delevery = Delivery.objects.filter(pregnancy_id=pregnancy)
        if(ext_delevery):
            messages.error(request, "Patient Has An Esisting Delivery Record")
            return redirect('pregnancy:create_delivery_page')
        
        delevery_date_st = datetime.strptime(delivery_date, "%Y-%m-%d").date()  # Convert string to date
        if delevery_date_st > date.today():
            messages.error(request, "Delivery cannot be a future date.")
            return redirect('pregnancy:create_delivery_page')
                

        
        delivery = Delivery.objects.create(
            pregnancy=pregnancy,
            delivery_date=delivery_date,
            delivery_status=delivery_status,
            mother_status=mother_status,
            child_status=child_status,
            head_doctor=staff,
            notes=notes
        )
        
        pregnancy.status = pregnancy_status
        pregnancy.save()
        
        messages.success(request, "Delivery record created successfully.")
        return redirect('pregnancy:delivery_list')
    return redirect('pregnancy:create_delivery_page')

@login_required
def update_delivery(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    
    if request.method == 'POST':


        delivery_date = request.POST.get('delivery_date', delivery.delivery_date)

        delevery_date_st = datetime.strptime(delivery_date, "%Y-%m-%d").date()  # Convert string to date
        if delevery_date_st > date.today():
            messages.error(request, "Delivery cannot be a future date.")
            return redirect('pregnancy:update_delivery_page', pk=pk)





        delivery.delivery_date = request.POST.get('delivery_date', delivery.delivery_date)
        delivery.delivery_status = request.POST.get('delivery_status', delivery.delivery_status)
        delivery.mother_status = request.POST.get('mother_status', delivery.mother_status)
        delivery.child_status = request.POST.get('child_status', delivery.child_status)
        delivery.notes = request.POST.get('notes', delivery.notes)
        delivery.save()

        pregnancy_status = request.POST.get('pregnancy_status')
        delivery.pregnancy.status = pregnancy_status
        delivery.pregnancy.save()
        
        messages.success(request, "Delivery record updated successfully.")
        return redirect('pregnancy:delivery_list')
    
    return redirect('pregnancy:update_delivery_page', pk=pk)

@login_required
def delete_delivery(request, pk):
    delivery = get_object_or_404(Delivery, pk=pk)
    delivery.delete()
    messages.success(request, "Delivery record deleted successfully.")
    return redirect('pregnancy:delivery_list')

@login_required
def render_appointment_form(request):
    patients = Patient.objects.all()
    staff_members = StaffProfile.objects.all()
    return render(request, 'appointments/create_appointment.html', {'patients': patients, 'staff_members': staff_members})


@login_required
def get_all_appointment(request):
    user = request.user
    
    if user.user_type == 'staff':
        staff = get_object_or_404(StaffProfile, user=user)
        assigned_appointments = Appointment.objects.filter(staff=staff).exclude(created_by=user)
        created_appointments = Appointment.objects.filter(created_by=user)
    else:
        patient = get_object_or_404(Patient, user=user)
        assigned_appointments = Appointment.objects.filter(patient=patient).exclude(created_by=user)
        created_appointments = Appointment.objects.filter(created_by=user)
    
    return render(request, 'appointments/appointment_list.html', {
        'assigned_appointments': assigned_appointments,
        'created_appointments': created_appointments
    })

@login_required
def create_appointment(request):
    if request.method == 'POST':
        patient_id = request.POST.get('patient')
        staff_id = request.POST.get('staff')
        date = request.POST.get('date')
        time = request.POST.get('time')
        reason_for_visit = request.POST.get('reason_for_visit')
        status = request.POST.get('status', 'pending')
        
        user = request.user
        
        # Check if user is a patient or staff
        if user.user_type == 'patient':
            patient = get_object_or_404(Patient, user=user)
            staff = get_object_or_404(StaffProfile, staff_id=staff_id)  # Patients must select a staff member
            status = 'pending'  # Patients cannot set status
        elif user.user_type == 'staff':
            staff = get_object_or_404(StaffProfile, user=user)
            patient = get_object_or_404(Patient, patient_id=patient_id)
        else:
            messages.error(request, "Invalid user type.")
            return redirect('pregnancy:create_appointment_form')
        
        # Prevent past dates/times
        appointment_datetime = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        appointment_datetime = timezone.make_aware(appointment_datetime)

        if appointment_datetime < timezone.now():
            messages.error(request, "Cannot schedule an appointment in the past.")
            return redirect('pregnancy:create_appointment_form')

        

        # Check for active pregnancy
        patient = get_object_or_404(Patient, patient_id=patient_id)
        pregnancy = Pregnancy.objects.filter(patient=patient, status='active').first()

        if not pregnancy:
            messages.error(request, "No active pregnancy found for this patient.")
            return redirect('pregnancy:create_appointment_form')
        else:
            Appointment.objects.create(
                patient=patient,
                staff=staff,
                date=date,
                time=time,
                reason_for_visit=reason_for_visit,
                status=status,
                pregnancy=pregnancy,
                created_by=user
            )
            
            messages.success(request, "Appointment created successfully.")
            return redirect('pregnancy:get_all_appointment')

    return render(request, 'appointments/create_appointment.html')


@login_required
def render_appointment_update(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    return render(request, 'appointments/update_appointment.html', {'appointment': appointment})



@login_required
def update_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    if request.method == 'POST':
        print("POST data:", request.POST)  # Debugging output
        user = request.user

        new_status = request.POST.get('status', appointment.status)
        new_date = request.POST.get('date') or str(appointment.date)  # Use existing date if missing
        new_time = request.POST.get('time') or appointment.time.strftime("%H:%M")  # Ensure correct time format
        new_reason = request.POST.get('reason_for_visit', appointment.reason_for_visit)

        # Prevent updating if status is cancelled or completed
        if appointment.status in ['cancelled', 'completed']:
            messages.error(request, "Cannot update a completed or cancelled appointment.")
            return redirect('pregnancy:get_all_appointment')

        # **Step 1: First, update details if appointment is still pending**
        if appointment.status == 'pending':
            try:
                appointment_datetime = datetime.strptime(f"{new_date} {new_time}", "%Y-%m-%d %H:%M")
                if not is_aware(appointment_datetime):
                    appointment_datetime = make_aware(appointment_datetime)
                
                if appointment_datetime < now():
                    messages.error(request, "Cannot schedule an appointment in the past.")
                    return redirect('pregnancy:update_appointment', appointment_id=appointment.id)

                appointment.date = new_date
                appointment.time = new_time
                appointment.reason_for_visit = new_reason
                appointment.save()  # Save details first

            except ValueError:
                messages.error(request, "Invalid date or time format.")
                return redirect('pregnancy:update_appointment', appointment_id=appointment.id)
            except Exception as e:
                messages.error(request, f"Error updating appointment details: {str(e)}")
                return redirect('pregnancy:update_appointment', appointment_id=appointment.id)

        # **Step 2: Now update status separately**
        if new_status and new_status != appointment.status:
            if appointment.status in ['pending', 'scheduled'] and new_status in ['scheduled', 'completed', 'cancelled']:
                appointment.status = new_status
            else:
                messages.error(request, "Invalid status update.")
                return redirect('pregnancy:get_all_appointment')

            try:
                appointment.save(update_status_only=True)  # Pass flag to bypass validation
                messages.success(request, "Appointment updated successfully.")
                return redirect('pregnancy:get_all_appointment')
            except Exception as e:
                messages.error(request, f"Error updating appointment status: {str(e)}")
                return redirect('pregnancy:update_appointment', appointment_id=appointment.id)

        messages.success(request, "Appointment updated successfully.")
        return redirect('pregnancy:get_all_appointment')

    return render(request, 'appointments/update_appointment.html', {'appointment': appointment})




@login_required
def delete_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    if request.user != appointment.created_by:
        messages.error(request, "You can only delete appointments you created.")
        return redirect('pregnancy:get_all_appointment')
    
    appointment.delete()
    messages.success(request, "Appointment deleted successfully.")
    return redirect('pregnancy:get_all_appointment')










@login_required
def pregnancy_report(request, pregnancy_id):
    # Fetch pregnancy details
    pregnancy = get_object_or_404(Pregnancy, pregnancy_id=pregnancy_id)
    patient = pregnancy.patient  # Get associated patient details
    
    # Fetch delivery details (if available)
    delivery = Delivery.objects.filter(pregnancy=pregnancy).first()
    
    # Fetch all related maternal health records, newest first
    health_records = MaternalHealthRecord.objects.filter(pregnancy=pregnancy).order_by('-date_recorded')
    
    # Fetch all medications related to those health records
    medications = Medication.objects.filter(health_record__in=health_records)
    
    context = {
        'pregnancy': pregnancy,
        'patient': patient,
        'delivery': delivery,
        'health_records': health_records,
        'medications': medications
    }
    
    return render(request, 'pregnancy_report.html', context)




@login_required
def record_details(request, record_id):
    # Fetch the specific health record
    record = get_object_or_404(MaternalHealthRecord, id=record_id)
    
    # Fetch all medications related to this health record
    medications = Medication.objects.filter(health_record=record)
    
    context = {
        'record': record,
        'medications': medications
    }
    
    return render(request, 'record_details_partial.html', context)





@login_required
def patient_pregnancy_records(request):
    user = request.user

    # Ensure user is a patient
    if not hasattr(user, 'patient'):
        return render(request, 'errors/403.html', {'message': 'Access Denied: Only patients can view this page'})

    patient = user.patient

    # Get all pregnancies related to this patient
    active_pregnancy = Pregnancy.objects.filter(patient=patient, status='active').first()
    completed_pregnancies = Pregnancy.objects.filter(patient=patient, status='completed').order_by('-conception_date')

    return render(request, 'patient_pregnancy_records.html', {
        'active_pregnancy': active_pregnancy,
        'completed_pregnancies': completed_pregnancies
    })
