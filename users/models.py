from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models import F

# Custom User Model
class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = [
        ('staff', 'Staff'),
        ('patient', 'Patient'),
    ]
    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES,
        default='patient',  # Default to 'patient' to avoid errors
        verbose_name="User Type"
    )

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"



# Staff Profile Model
class StaffProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='staff_profile')
    STAFF_TYPE_CHOICES = [
        ('admin', 'Admin'),
        ('mid_wife', 'Mid Wife'),
        ('clerk', 'Clerk'),
    ]
    staff_id = models.CharField(max_length=10, unique=True, blank=True, null=True)  # Custom ID like EMP001
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    staff_type = models.CharField(max_length=10, choices=STAFF_TYPE_CHOICES)

    def is_mid_wife(self):
        return self.staff_type == 'mid_wife' or self.staff_type == 'clerk'

    def save(self, *args, **kwargs):
        if not self.staff_id:
            # Get the highest ID using proper Max aggregation
            last_id = StaffProfile.objects.aggregate(max_id=models.Max('id'))['max_id'] or 0
            self.staff_id = f"EMP{str(last_id + 1).zfill(3)}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.staff_type})"

# Patient Model
class Patient(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='patient')
    patient_id = models.CharField(max_length=10, unique=True, blank=True, null=True)  # Custom ID like PAT001
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=15)
    emergency_contact = models.CharField(max_length=15)
    address = models.TextField()

    def save(self, *args, **kwargs):
        if not self.patient_id:
            last_id = Patient.objects.last().id if Patient.objects.exists() else 0
            self.patient_id = f"PAT{str(last_id + 1).zfill(3)}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.first_name} {self.last_name} (Patient)"
