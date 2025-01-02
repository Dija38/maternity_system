from django.conf import settings
from django.db import models
from django.forms import ValidationError  # type: ignore
from users.models import Patient, StaffProfile

# Create your models here.
class Pregnancy(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='pregnancies')
    conception_date = models.DateField()
    due_date = models.DateField(blank=True, null=True)
    # delivery_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=15, choices=[
        ('active', 'Active'),
        ('completed', 'Completed')
    ], default='active')

    def save(self, *args, **kwargs):
        if self.conception_date and not self.due_date:
            from datetime import timedelta
            self.due_date = self.conception_date + timedelta(days=280)  # 40 weeks
        super().save(*args, **kwargs)


def ultrasound_upload_path(instance, filename):
    return f"ultrasounds/{instance.pregnancy.patient.id}/{filename}"


class MaternalHealthRecord(models.Model):
    pregnancy = models.ForeignKey(Pregnancy, on_delete=models.CASCADE, related_name='health_records')
    date_recorded = models.DateField(auto_now_add=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2)
    blood_pressure = models.CharField(max_length=10)
    sugar_level = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    fetal_heart_rate = models.IntegerField()
    ultrasound_report = models.FileField(upload_to=ultrasound_upload_path, blank=True, null=True)
    notes = models.TextField(blank=True)


class Medication(models.Model):
    pregnancy = models.ForeignKey(Pregnancy, on_delete=models.CASCADE, related_name='medications')
    prescribed_by = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, related_name='medications')
    name = models.CharField(max_length=255)
    dosage = models.CharField(max_length=255)
    instructions = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)

    def clean(self):
        if self.end_date and self.end_date < self.start_date:
            raise ValidationError("End date cannot be earlier than start date.")


class RiskAssessment(models.Model):
    pregnancy = models.OneToOneField(Pregnancy, on_delete=models.CASCADE, related_name='risk_assessment')
    risk_level = models.CharField(max_length=10, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High')
    ])
    assessed_by = models.ForeignKey(StaffProfile, on_delete=models.SET_NULL, null=True, related_name='risk_assessments')
    assessment_date = models.DateField(auto_now_add=True)
    notes = models.TextField(blank=True)


from django.core.exceptions import ValidationError


# from django.db import models
# from django.core.exceptions import ValidationError
# from django.conf import settings
# from datetime import datetime

class Appointment(models.Model):
    patient = models.ForeignKey('users.Patient', on_delete=models.CASCADE, related_name='appointments', verbose_name='Patient')
    staff = models.ForeignKey('users.StaffProfile', on_delete=models.CASCADE, related_name='appointments', verbose_name='Assigned Staff')

    # patient = models.ForeignKey(Patient,on_delete=models.CASCADE,related_name='appointments',verbose_name='Patient')
    # staff = models.ForeignKey(StaffProfile,on_delete=models.CASCADE,related_name='appointments',verbose_name='Assigned Staff')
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
        self.clean()  # Validate the appointment rules
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Appointment for {self.patient} with {self.staff} on {self.date} at {self.time}"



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

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.pregnancy:
            self.pregnancy.status = 'completed'
            self.pregnancy.save()
