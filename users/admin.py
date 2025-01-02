from django.contrib import admin
# Register your models here.
from .models import StaffProfile,CustomUser,Patient,CustomUser
from django.contrib.auth.admin import UserAdmin

# Register CustomUser with the default admin configuration, but include all fields
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    # Use Django's default configuration for the user admin panel but specify fields
    list_display = ('username', 'email', 'first_name', 'last_name', 'user_type', 'is_staff', 'is_active', 'date_joined', 'last_login')
    list_filter = ('user_type', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'user_type')
    ordering = ('username',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'user_type')}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'user_type', 'is_staff', 'is_active'),
        }),
    )


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ('staff_id', 'first_name', 'last_name', 'staff_type', 'phone', 'address')
    search_fields = ('staff_id', 'first_name', 'last_name', 'staff_type')
    list_filter = ('staff_type',)



@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'first_name', 'last_name', 'date_of_birth', 'phone', 'emergency_contact', 'address')
    search_fields = ('patient_id', 'first_name', 'last_name', 'phone')
