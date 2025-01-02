# from django.urls import path
# from . import views

urlpatterns = [
    # Pregnancy
    # path('<int:patient_id>/pregnancies/', views.list_pregnancies, name='list_pregnancies'),
    # path('<int:patient_id>/pregnancies/create/', views.create_pregnancy, name='create_pregnancy'),
    # path('pregnancies/<int:pregnancy_id>/update/', views.update_pregnancy, name='update_pregnancy'),
    # path('pregnancies/<int:pregnancy_id>/delete/', views.delete_pregnancy, name='delete_pregnancy'),

    # # Medications
    # path('pregnancies/<int:pregnancy_id>/medications/', views.list_medications, name='list_medications'),
    # path('pregnancies/<int:pregnancy_id>/medications/create/', views.create_medication, name='create_medication'),
    # path('medications/<int:medication_id>/update/', views.update_medication, name='update_medication'),
    # path('medications/<int:medication_id>/delete/', views.delete_medication, name='delete_medication'),

    # # Risk Assessments
    # path('pregnancies/<int:pregnancy_id>/risk-assessment/', views.view_risk_assessment, name='view_risk_assessment'),
    # path('pregnancies/<int:pregnancy_id>/risk-assessment/create-or-update/', views.create_or_update_risk_assessment, name='create_or_update_risk_assessment'),
    # # path('pregnancies/<int:pregnancy_id>/risk-assessment/delete/', views.delete_risk_assessment, name='delete_risk_assessment'),

    # # Appointments
    # path('<int:patient_id>/appointments/', views.list_appointments, name='list_appointments'),
    # path('<int:patient_id>/appointments/create/', views.create_appointment, name='create_appointment'),
    # path('appointments/<int:appointment_id>/update/', views.update_appointment, name='update_appointment'),
    # path('appointments/<int:appointment_id>/delete/', views.delete_appointment, name='delete_appointment'),
]

from django.urls import path
from . import views

urlpatterns = [
    # Pregnancy URLs
    path('pregnancy/create/', views.create_pregnancy_page, name='create_pregnancy_page'),
    path('pregnancy/create_logic/', views.create_pregnancy, name='create_pregnancy'),
    path('pregnancy/update/<int:pk>/', views.update_pregnancy_page, name='update_pregnancy_page'),
    path('pregnancy/update_logic/<int:pk>/', views.update_pregnancy, name='update_pregnancy'),
    path('pregnancy/list/', views.list_pregnancies, name='pregnancy_list'),
    path('pregnancy/detail/<int:pk>/', views.detail_pregnancy, name='pregnancy_detail'),
    path('pregnancy/delete/<int:pk>/', views.delete_pregnancy, name='delete_pregnancy'),

    # Maternal Health Record URLs
    path('health_record/create/', views.create_maternal_health_record_page, name='create_maternal_health_record_page'),
    path('health_record/create_logic/', views.create_maternal_health_record, name='create_maternal_health_record'),
    path('health_record/update/<int:pk>/', views.update_maternal_health_record_page, name='update_maternal_health_record_page'),
    path('health_record/update_logic/<int:pk>/', views.update_maternal_health_record, name='update_maternal_health_record'),
    path('health_record/list/', views.list_maternal_health_records, name='maternal_health_record_list'),
    path('health_record/detail/<int:pk>/', views.detail_maternal_health_record, name='maternal_health_record_detail'),
    path('health_record/delete/<int:pk>/', views.delete_maternal_health_record, name='delete_maternal_health_record'),

    # Medication URLs
    path('medication/create/', views.create_medication_page, name='create_medication_page'),
    path('medication/create_logic/', views.create_medication, name='create_medication'),
    path('medication/update/<int:pk>/', views.update_medication_page, name='update_medication_page'),
    path('medication/update_logic/<int:pk>/', views.update_medication, name='update_medication'),
    path('medication/list/', views.list_medications, name='medication_list'),
    path('medication/detail/<int:pk>/', views.detail_medication, name='medication_detail'),
    path('medication/delete/<int:pk>/', views.delete_medication, name='delete_medication'),

    # Risk Assessment URLs
    path('risk_assessment/create/', views.create_risk_assessment_page, name='create_risk_assessment_page'),
    path('risk_assessment/create_logic/', views.create_risk_assessment, name='create_risk_assessment'),
    path('risk_assessment/update/<int:pk>/', views.update_risk_assessment_page, name='update_risk_assessment_page'),
    path('risk_assessment/update_logic/<int:pk>/', views.update_risk_assessment, name='update_risk_assessment'),
    path('risk_assessment/list/', views.list_risk_assessments, name='risk_assessment_list'),
    path('risk_assessment/detail/<int:pk>/', views.detail_risk_assessment, name='risk_assessment_detail'),
    path('risk_assessment/delete/<int:pk>/', views.delete_risk_assessment, name='delete_risk_assessment'),

    # Delivery URLs
    path('delivery/create/', views.create_delivery_page, name='create_delivery_page'),
    path('delivery/create_logic/', views.create_delivery, name='create_delivery'),
    path('delivery/update/<int:pk>/', views.update_delivery_page, name='update_delivery_page'),
    path('delivery/update_logic/<int:pk>/', views.update_delivery, name='update_delivery'),
    path('delivery/list/', views.list_deliveries, name='delivery_list'),
    path('delivery/detail/<int:pk>/', views.detail_delivery, name='delivery_detail'),
    path('delivery/delete/<int:pk>/', views.delete_delivery, name='delete_delivery'),


    # Appointment URLs
    path('appointment/create/', views.render_appointment_form, name='create_appointment_form'),
    path('appointment/create_logic/', views.create_appointment, name='create_appointment'),
    path('appointment/update/<int:appointment_id>/', views.render_appointment_update, name='render_appointment_update'),
    path('appointment/update/status/<int:appointment_id>/', views.update_appointment_status, name='update_appointment_status'),
    path('appointment/update/body/<int:appointment_id>/', views.update_appointment_body, name='update_appointment_body'),
    path('appointment/attendance/', views.get_all_attendance, name='get_all_attendance'),
    path('appointment/detail/<int:appointment_id>/', views.get_appointment_details, name='get_appointment_details'),
    path('appointment/delete/<int:appointment_id>/', views.delete_appointment, name='delete_appointment'),

]
