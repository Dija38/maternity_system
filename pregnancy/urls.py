from django.urls import path
from . import views

app_name = 'pregnancy'
urlpatterns = [

    # Patient Pregnancy Records Page
    path('pregnancy/records/', views.patient_pregnancy_records, name='patient_pregnancy_records'),

    # Pregnancy Report URL
    path('pregnancy/report/<str:pregnancy_id>/', views.pregnancy_report, name='pregnancy_report'),
    
    # Medical Record Details (for modal popup)
    path('record_details/<int:record_id>/', views.record_details, name='record_details'),


    # Pregnancy URLs
    path('pregnancy/create/', views.create_pregnancy_page, name='create_pregnancy_page'),
    path('pregnancy/create_logic/', views.create_pregnancy, name='create_pregnancy'),
    path('pregnancy/update/<str:pk>/', views.update_pregnancy_page, name='update_pregnancy_page'),
    path('pregnancy/update_logic/<str:pk>/', views.update_pregnancy, name='update_pregnancy'),
    path('pregnancy/list/', views.list_pregnancies, name='pregnancy_list'),
    # path('pregnancy/detail/<int:pk>/', views.detail_pregnancy, name='pregnancy_detail'),
    path('pregnancy/delete/<str:pk>/', views.delete_pregnancy, name='delete_pregnancy'),

    # Maternal Health Record URLs
    path('health_record/create/', views.create_maternal_health_page, name='create_maternal_health_record_page'),
    path('health_record/create_logic/', views.create_maternal_health, name='create_maternal_health_record'),
    path('health_record/update/<int:pk>/', views.update_maternal_health_page, name='update_maternal_health_record_page'),
    path('health_record/update_logic/<int:pk>/', views.update_maternal_health, name='update_maternal_health_record'),
    path('health_record/list/', views.list_maternal_health_records, name='maternal_health_record_list'),
    # path('health_record/detail/<int:pk>/', views.detail_maternal_health_record, name='maternal_health_record_detail'),
    path('health_record/delete/<int:pk>/', views.delete_maternal_health_record, name='delete_maternal_health_record'),


    # Delivery URLs
    path('delivery/create/', views.create_delivery_page, name='create_delivery_page'),
    path('delivery/create_logic/', views.create_delivery, name='create_delivery'),
    path('delivery/update/<int:pk>/', views.update_delivery_page, name='update_delivery_page'),
    path('delivery/update_logic/<int:pk>/', views.update_delivery, name='update_delivery'),
    path('delivery/list/', views.list_deliveries, name='delivery_list'),
    path('delivery/delete/<int:pk>/', views.delete_delivery, name='delete_delivery'),


    # Appointment URLs
    path('appointment/create/', views.render_appointment_form, name='create_appointment_form'),
    path('appointment/create_logic/', views.create_appointment, name='create_appointment'),
    path('appointment/update/<int:appointment_id>/', views.render_appointment_update, name='render_appointment_update'),
    path('appointment/update/logic/<int:appointment_id>/', views.update_appointment, name='update_appointment'),
    path('appointment/list/', views.get_all_appointment, name='get_all_appointment'),
    path('appointment/delete/<int:appointment_id>/', views.delete_appointment, name='delete_appointment'),

]
