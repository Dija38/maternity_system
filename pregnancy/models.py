from django.conf import settings
from django.db import models
from django.forms import ValidationError  # type: ignore
from users.models import Patient, StaffProfile
from django.core.exceptions import ValidationError
from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from datetime import datetime, timedelta
from users.models import Patient, StaffProfile
from datetime import date
from django.utils.translation import gettext_lazy as _

# Create your models here.

class Pregnancy(models.Model):
    pregnancy_id = models.CharField(max_length=10, unique=True, blank=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='pregnancies')
    conception_date = models.DateField()
    due_date = models.DateField(blank=True, null=True)
    status = models.CharField(
        max_length=15, 
        choices=[('active', 'Active'), ('completed', 'Completed')],
        default='active'
    )

    def clean(self):
        # Validate conception date
        if self.conception_date:
            # Ensure conception_date is a date object
            try:
                if isinstance(self.conception_date, str):
                    conception_date = datetime.strptime(self.conception_date, '%Y-%m-%d').date()
                    self.conception_date = conception_date
            except ValueError:
                raise ValidationError({'conception_date': _('Invalid date format. Use YYYY-MM-DD')})
            
            if self.conception_date > date.today():
                raise ValidationError({'conception_date': _('Conception date cannot be in the future.')})

            # Always update due date when conception date changes
            try:
                self.due_date = self.conception_date + timedelta(days=280)
            except (ValueError, TypeError):
                raise ValidationError({'conception_date': _('Invalid date for due date calculation')})

        # Validate only one active pregnancy
        if self.status == 'active':
            active_pregnancy = Pregnancy.objects.filter(
                patient=self.patient, 
                status='active'
            ).exclude(id=self.id).first()
            
            if active_pregnancy:
                raise ValidationError({
                    'status': _('Patient already has an active pregnancy (ID: %(preg_id)s)') % 
                    {'preg_id': active_pregnancy.pregnancy_id}
                })

    def save(self, *args, **kwargs):
        if not self.pregnancy_id:
            last_id = Pregnancy.objects.aggregate(max_id=models.Max('id'))['max_id'] or 0
            self.pregnancy_id = f"PREG{str(last_id + 1).zfill(3)}"

        self.full_clean()
        super().save(*args, **kwargs)

def tests_upload_path(instance, filename):
    return f"tests/{instance.pregnancy.patient.id}/{filename}"


class MaternalHealthRecord(models.Model):
    pregnancy = models.ForeignKey(Pregnancy, on_delete=models.CASCADE, related_name='health_records')
    assessed_by = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, related_name='health_records')
    date_recorded = models.DateField(auto_now_add=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2)
    blood_pressure = models.CharField(max_length=10)
    sugar_level = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    fetal_heart_rate = models.IntegerField()
    test_report = models.FileField(upload_to=tests_upload_path, blank=True, null=True)
    notes = models.TextField(blank=True)

class Medication(models.Model):
    health_record = models.ForeignKey(MaternalHealthRecord, on_delete=models.CASCADE, related_name='medications')
    prescribed_by = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, related_name='medications')
    name = models.CharField(max_length=255)
    dosage = models.CharField(max_length=255)
    instructions = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)

    def save(self, *args, **kwargs):
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationError(_('Start date cannot be after end date.'))
        super().save(*args, **kwargs)


class RiskAssessment(models.Model):
    pregnancy = models.OneToOneField(Pregnancy, on_delete=models.CASCADE, related_name='risk_assessment')
    risk_level = models.CharField(max_length=10, choices=[
        ('low', 'Low'),
        ('moderate', 'Moderate'),
        ('high', 'High')
    ])
    assessed_by = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, related_name='risk_assessments')
    assessment_date = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True)

class Appointment(models.Model):
    patient = models.ForeignKey('users.Patient', on_delete=models.CASCADE, related_name='appointments', verbose_name='Patient')
    staff = models.ForeignKey('users.StaffProfile', on_delete=models.CASCADE, related_name='appointments', verbose_name='Assigned Staff')

    date = models.DateField(verbose_name='Appointment Date')
    time = models.TimeField(verbose_name='Appointment Time')
    reason_for_visit = models.TextField(verbose_name='Reason for Visit')
    status = models.CharField(
        max_length=15,
        choices=[
            ('pending', 'Pending'),
            ('scheduled', 'Scheduled'),
            ('completed', 'Completed'),
            ('cancelled', 'Cancelled')
        ],
        default='pending',
        verbose_name='Appointment Status'
    )
    pregnancy = models.ForeignKey(Pregnancy,on_delete=models.CASCADE,null=True,blank=True,related_name='appointments',verbose_name='Pregnancy Record')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE, related_name='created_appointments')   
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')

    def clean(self):
        # Prevent changes to critical fields if the appointment is scheduled
        if self.pk and self.status == 'scheduled':
            original = Appointment.objects.get(pk=self.pk)
            if (
                original.date != self.date or
                original.time != self.time or
                original.reason_for_visit != self.reason_for_visit
            ):
                raise ValidationError(
                    "You cannot modify the date, time, or reason for visit once the appointment is scheduled."
                )

    def save(self, *args, **kwargs):
        # Skip validation if only the status is changing
        if 'update_status_only' not in kwargs:
            self.clean()  # Validate the appointment rules
        
        kwargs.pop('update_status_only', None)  # Remove custom flag
        super().save(*args, **kwargs)


class Delivery(models.Model):
    pregnancy = models.OneToOneField(Pregnancy, on_delete=models.CASCADE, related_name='delivery')
    delivery_date = models.DateField()
    delivery_status = models.CharField(max_length=15, choices=[
        ('safe', 'Safe'),
        ('complicated', 'Complicated')
    ])
    mother_status = models.CharField(max_length=10, choices=[
        ('alive', 'Alive'),
        ('deceased', 'Deceased')
    ])
    child_status = models.CharField(max_length=10, choices=[
        ('alive', 'Alive'),
        ('deceased', 'Deceased')
    ])
    head_doctor = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, related_name='deliveries')
    notes = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.pregnancy:
            self.pregnancy.status = 'completed'
            self.pregnancy.save()
