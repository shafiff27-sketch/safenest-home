from django.urls import path
from . import views

app_name = 'energy'

urlpatterns = [
    # Main views
    path('', views.index, name='index'),
    path('dashboard/', views.energy_dashboard, name='dashboard'),
    
    # API endpoints
    path('api/sources/', views.energy_sources_api, name='api_sources'),
    path('api/log-reading/', views.log_energy_reading, name='api_log_reading'),
    path('api/stats/', views.energy_stats, name='api_stats'),
    path('api/usage-chart/', views.energy_usage_chart, name='api_usage_chart'),
    path('api/optimization/', views.create_optimization, name='api_optimization'),
    path('api/forecasts/', views.get_energy_forecasts, name='api_forecasts'),
    path('api/optimization-feedback/', views.submit_optimization_feedback, name='api_optimization_feedback'),
]
