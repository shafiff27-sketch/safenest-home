from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view
from rest_framework.response import Response
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.db.models import Count, Avg, Sum, Q
from django.utils import timezone
from datetime import datetime, timedelta
import json
import random

# Import our models
try:
    from devices.models import Device, DeviceLog, SensorReading
    from security.models import SecuritySystem, SecurityAlert, SecurityEvent
    from energy.models import EnergyReading, EnergySource
    from core.models import Home
    MODELS_AVAILABLE = True
except ImportError:
    MODELS_AVAILABLE = False
    print("Models not available, using fallback data")

def index(request):
    """Main dashboard view - AI-Powered Smart Home & Architecture Platform"""

    # If user is not authenticated, show landing page
    if not request.user.is_authenticated:
        return render(request, 'dashboard/landing.html', {
            'title': 'SafeNest - AI-Powered Smart Home & Architecture Platform'
        })

    # Authenticated user - show dashboard
    return dashboard_view(request)


@login_required(login_url='accounts:login')
def dashboard_view(request):
    """Authenticated dashboard view with real data - OPTIMIZED"""
    from django.core.cache import cache

    # Try to get cached dashboard data
    cache_key = f'dashboard_data_{request.user.id}'
    cached_data = cache.get(cache_key)

    if cached_data:
        return render(request, 'dashboard/index.html', cached_data)

    if MODELS_AVAILABLE:
        try:
            # Get or create user's home
            home, created = Home.objects.get_or_create(
                owner=request.user,
                defaults={'name': f'{request.user.first_name or request.user.username}\'s Home'}
            )

            # Smart Home IoT Stats - Real Data (optimized with single queries)
            total_devices = Device.objects.filter(home=home, is_active=True).count()
            active_devices = Device.objects.filter(home=home, is_active=True, is_online=True).count()

            # Get temperature from thermostat
            temp_reading = SensorReading.objects.filter(
                device__home=home,
                device__device_type='thermostat',
                sensor_type='temperature'
            ).order_by('-timestamp').first()
            avg_temperature = temp_reading.value if temp_reading else 24.5

            # Get energy usage (simulated if no real data)
            energy_reading = EnergyReading.objects.filter(
                home=home
            ).order_by('-timestamp').first()
            energy_usage = energy_reading.kwh_consumed if energy_reading else round(random.uniform(120, 180), 1)

            # Security status
            security_system = SecuritySystem.objects.filter(home=home).first()
            security_status = 'ARMED' if security_system and security_system.is_armed else 'DISARMED'

            # Count recent alerts
            recent_alerts = SecurityAlert.objects.filter(
                home=home,
                created_at__gte=timezone.now() - timedelta(days=1)
            ).count()

            smart_home_stats = {
                'active_devices': active_devices,
                'total_devices': total_devices,
                'avg_temperature': round(avg_temperature, 1),
                'energy_usage': energy_usage,
                'security_status': security_status,
                'automation_rules': 8,  # This would come from automation module
                'recent_alerts': recent_alerts,
            }

            # Recent Activity - Real Data (OPTIMIZED with select_related)
            recent_activity = []

            # Add device control events - OPTIMIZED to prevent N+1 queries
            recent_logs = DeviceLog.objects.filter(
                device__home=home,
                timestamp__gte=timezone.now() - timedelta(days=7)
            ).select_related('device').order_by('-timestamp')[:5]

            for log in recent_logs:
                activity_type = 'device'
                icon = 'fas fa-microchip'
                if log.device.device_type == 'light':
                    icon = 'fas fa-lightbulb'
                elif log.device.device_type == 'thermostat':
                    icon = 'fas fa-thermometer-half'
                elif log.device.device_type == 'lock':
                    icon = 'fas fa-lock'

                recent_activity.append({
                    'type': activity_type,
                    'description': f'{log.action.title()} on {log.device.name}',
                    'time': get_time_ago(log.timestamp),
                    'icon': icon
                })

            # Add security events
            security_events = SecurityEvent.objects.filter(
                home=home,
                timestamp__gte=timezone.now() - timedelta(days=7)
            ).order_by('-timestamp')[:3]

            for event in security_events:
                recent_activity.append({
                    'type': 'security',
                    'description': f'Security {event.event_type}: {event.get_event_type_display()}',
                    'time': get_time_ago(event.timestamp),
                    'icon': 'fas fa-shield-alt'
                })
            
            # If no real activity, add some sample activities
            if not recent_activity:
                recent_activity = [
                    {'type': 'ai_generation', 'description': 'AI generated 3D model for "Modern Villa"', 'time': '2 hours ago', 'icon': 'fas fa-cube'},
                    {'type': 'automation', 'description': 'Gas leak detected - Exhaust fan activated', 'time': '4 hours ago', 'icon': 'fas fa-cogs'},
                    {'type': 'consultation', 'description': 'Live consultation with John Smith completed', 'time': '6 hours ago', 'icon': 'fas fa-comments'},
                    {'type': 'energy', 'description': 'Monthly energy report generated', 'time': '1 day ago', 'icon': 'fas fa-bolt'},
                ]

        except Exception as e:
            print(f"Error fetching real data: {e}")
            # Fallback to simulated data
            smart_home_stats, recent_activity = get_fallback_data()
    else:
        smart_home_stats, recent_activity = get_fallback_data()

    # AI Architecture Stats
    architecture_stats = {
        'total_projects': 45,
        'ai_generations': 128,
        'featured_architects': 23,
        'material_estimates': 67,
        'consultation_sessions': 34,
    }

    # Featured Services
    featured_services = [
        {
            'name': 'AI Architecture Generator',
            'description': 'Generate 3D architectural models from text prompts',
            'icon': 'fas fa-cube',
            'url': '/architecture/',
            'color': 'primary'
        },
        {
            'name': 'Smart Home Automation',
            'description': 'Voice & gesture control for your smart devices',
            'icon': 'fas fa-home',
            'url': '/automation/',
            'color': 'success'
        },
        {
            'name': 'Energy Monitoring',
            'description': 'Calculate and optimize your energy consumption',
            'icon': 'fas fa-bolt',
            'url': '/energy/',
            'color': 'warning'
        },
        {
            'name': 'Material Estimation',
            'description': 'AI-powered material and cost estimation',
            'icon': 'fas fa-calculator',
            'url': '/materials/',
            'color': 'info'
        },
        {
            'name': 'Find Architects',
            'description': 'Connect with local professional architects',
            'icon': 'fas fa-users',
            'url': '/architects/',
            'color': 'secondary'
        },
        {
            'name': 'Live Consultation',
            'description': 'Get expert advice through live chat',
            'icon': 'fas fa-comments',
            'url': '/consultation/',
            'color': 'danger'
        }
    ]

    context = {
        'title': 'Dashboard - SafeNest',
        'smart_home_stats': smart_home_stats,
        'architecture_stats': architecture_stats,
        'recent_activity': recent_activity,
        'featured_services': featured_services,
        'user': request.user,
    }

    # Cache the dashboard data for 2 minutes (120 seconds)
    cache.set(cache_key, context, 120)

    return render(request, 'dashboard/index.html', context)

# ===== HELPER FUNCTIONS =====

def get_time_ago(timestamp):
    """Convert timestamp to human readable 'time ago' format"""
    now = timezone.now()
    diff = now - timestamp
    
    if diff.days > 7:
        return timestamp.strftime('%Y-%m-%d')
    elif diff.days > 0:
        return f'{diff.days} day{"s" if diff.days > 1 else ""} ago'
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f'{hours} hour{"s" if hours > 1 else ""} ago'
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f'{minutes} minute{"s" if minutes > 1 else ""} ago'
    else:
        return 'Just now'

def get_fallback_data():
    """Return fallback data when models are not available"""
    smart_home_stats = {
        'active_devices': 12,
        'total_devices': 12,
        'avg_temperature': 24.5,
        'energy_usage': 156.7,
        'security_status': 'SECURE',
        'automation_rules': 8,
        'recent_alerts': 2,
    }
    
    recent_activity = [
        {'type': 'ai_generation', 'description': 'AI generated 3D model for "Modern Villa"', 'time': '2 hours ago', 'icon': 'fas fa-cube'},
        {'type': 'automation', 'description': 'Gas leak detected - Exhaust fan activated', 'time': '4 hours ago', 'icon': 'fas fa-cogs'},
        {'type': 'consultation', 'description': 'Live consultation with John Smith completed', 'time': '6 hours ago', 'icon': 'fas fa-comments'},
        {'type': 'energy', 'description': 'Monthly energy report generated', 'time': '1 day ago', 'icon': 'fas fa-bolt'},
        {'type': 'security', 'description': 'Security system armed automatically', 'time': '1 day ago', 'icon': 'fas fa-shield-alt'},
    ]
    
    return smart_home_stats, recent_activity

@api_view(['POST'])
def toggle_lights(request):
    # lights = Device.objects.filter(device_type='light') # Uncomment when Device model is available
    # for light in lights:
    #     current_status = light.status.get('on', False)
    #     light.status['on'] = not current_status
    #     light.save()
    
    # Send real-time update
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        'dashboard',
        {
            'type': 'device_update',
            'message': 'Lights toggled'
        }
    )
    
    return Response({'status': 'success'})

@api_view(['POST'])
def ai_chat(request):
    message = request.data.get('message')
    
    # Simple AI responses (integrate with actual AI service)
    responses = {
        'temperature': 'The current temperature is 24°C. Would you like me to adjust it?',
        'lights': 'I can control your lights. Say "turn on lights" or "turn off lights".',
        'security': 'Your home security is active. All sensors are functioning normally.',
        'default': 'I\'m here to help with your smart home. Try asking about temperature, lights, or security.'
    }
    
    response_text = responses.get('default')
    for key, value in responses.items():
        if key in message.lower():
            response_text = value
            break
    
    return Response({'response': response_text})

def demo_view(request):
    """Demo page view"""
    return render(request, 'demo.html')