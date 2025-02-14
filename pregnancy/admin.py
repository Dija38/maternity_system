from django.contrib import admin
from .models import Pregnancy, MaternalHealthRecord, Medication, RiskAssessment, Appointment, Delivery


@admin.register(Pregnancy)
class PregnancyAdmin(admin.ModelAdmin):
    list_display = ('patient', 'conception_date', 'due_date', 'status')
    list_filter = ('status', 'due_date')
    search_fields = ('patient__name',)
    ordering = ('-conception_date',)


@admin.register(MaternalHealthRecord)
class MaternalHealthRecordAdmin(admin.ModelAdmin):
    list_display = ('pregnancy', 'date_recorded', 'weight', 'blood_pressure', 'fetal_heart_rate')
    search_fields = ('pregnancy__patient__name',)
    list_filter = ('date_recorded',)
    ordering = ('-date_recorded',)


@admin.register(Medication)
class MedicationAdmin(admin.ModelAdmin):
    list_display = ('health_record', 'name', 'prescribed_by', 'start_date', 'end_date')
    search_fields = ('name', 'pregnancy__patient__name', 'prescribed_by__staff_id')
    list_filter = ('start_date', 'end_date')
    ordering = ('-start_date',)


@admin.register(RiskAssessment)
class RiskAssessmentAdmin(admin.ModelAdmin):
    list_display = ('pregnancy', 'risk_level', 'assessed_by', 'assessment_date')
    search_fields = ('pregnancy__patient__name', 'assessed_by__staff_id')
    list_filter = ('risk_level', 'assessment_date')
    ordering = ('-assessment_date',)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'staff', 'date', 'time', 'status', 'pregnancy','created_by')
    search_fields = ('patient__name', 'staff__staff_id', 'reason_for_visit')
    list_filter = ('status', 'date', 'staff')
    ordering = ('-date', '-time')


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ('pregnancy', 'delivery_date', 'delivery_status', 'mother_status', 'child_status', 'head_doctor')
    search_fields = ('pregnancy__patient__name', 'head_doctor__staff_id')
    list_filter = ('delivery_status', 'mother_status', 'child_status', 'delivery_date')
    ordering = ('-delivery_date',)
