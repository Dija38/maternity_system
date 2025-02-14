from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('', views.render_login_page, name='login'),
    path('handle-login/', views.handle_login, name='handle_login'),
    path('logout/', views.handle_logout, name='logout'),
    path('patient-dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('staff-dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),


    # Staff URLs
    # path('staff/dashboard', views.staff_dashboard, name='staff_dashboard'),
    path('staff/', views.list_staff, name='list_staff'),
    path('staff/create/', views.create_staff, name='create_staff'),
    path('staff/create_form/', views.create_staff_form, name='create_staff_form'),
    path('staff/update_form/<str:staff_id>/', views.update_staff_form, name='update_staff_form'),
    path('staff/<str:staff_id>/update/', views.update_staff, name='update_staff'),
    path('staff/<str:staff_id>/delete/', views.delete_staff, name='delete_staff'),
    path('staff/<str:staff_id>/', views.staff_detail, name='staff_detail'),

    # Patient URLs
    # path('patient/dashboard', views.patient_dashboard, name='patient_dashboard'),
    path('patients/', views.list_patients, name='list_patients'),
    path('patients/create_form/', views.create_patient_form, name='create_patient_form'),
    path('patients/create/', views.create_patient, name='create_patient'),
    path('patients/update_form/<str:patient_id>/', views.update_patient_form, name='update_patient_form'),
    path('patients/<str:patient_id>/update/', views.update_patient, name='update_patient'),
    path('patients/<str:patient_id>/delete/', views.delete_patient, name='delete_patient'),
    path('patients/<str:patient_id>/', views.patient_detail, name='patient_detail'),
]
