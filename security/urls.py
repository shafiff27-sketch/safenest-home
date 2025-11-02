from django.urls import path
from . import views

app_name = 'security'

urlpatterns = [
    path('', views.index, name='index'),
    path('dashboard/', views.security_dashboard, name='security_dashboard'),
    path('alerts/', views.security_alerts, name='security_alerts'),

    # API endpoints
    path('api/status/', views.security_status, name='api_status'),
    path('api/arm/', views.arm_security, name='api_arm'),
    path('api/disarm/', views.disarm_security, name='api_disarm'),
]
