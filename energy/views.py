from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import EnergyReading, EnergyTip, Appliance, UserEnergyProfile
from core.models import Home
from devices.models import Device

@login_required(login_url='accounts:login')
def index(request):
    """Display energy monitoring dashboard"""
    context = {
        'title': 'Energy Monitoring - SafeNest',
        'page': 'energy'
    }
    return render(request, 'energy/index.html', context)

@login_required
def energy_dashboard(request):
    """User's comprehensive energy dashboard - STUB VERSION"""
    context = {
        'title': 'Energy Dashboard - SafeNest',
        'page': 'energy',
        'recent_readings': [],
        'todays_usage': None,
        'energy_sources': [],
        'active_optimizations': [],
        'recent_alerts': []
    }
    return render(request, 'energy/dashboard.html', context)

@api_view(['GET'])
def energy_sources_api(request):
    """API to get energy sources for a home - STUB VERSION"""
    home_id = request.GET.get('home_id')
    if not home_id:
        return Response({'error': 'home_id is required'}, status=400)

    try:
        home = Home.objects.get(id=home_id)
        sources_data = [
            {
                'id': 1,
                'name': 'Main Grid',
                'type': 'grid',
                'capacity_kw': 10.0,
                'current_capacity_kw': 7.0,
                'is_online': True,
                'last_update': timezone.now().isoformat(),
                'efficiency': 95.0
            }
        ]
        return Response({'sources': sources_data})
    except Home.DoesNotExist:
        return Response({'error': 'Home not found'}, status=404)

@api_view(['POST'])
def log_energy_reading(request):
    """API endpoint for IoT devices to log energy readings - STUB VERSION"""
    return Response({'success': True, 'message': 'Reading logged (stub)'})

@api_view(['GET'])
def energy_stats(request):
    """Get energy statistics - STUB VERSION"""
    return Response({
        'today_consumption': 0,
        'month_consumption': 0,
        'cost_today': 0,
        'cost_month': 0
    })

@api_view(['GET'])
def energy_usage_chart(request):
    """Get energy usage chart data - STUB VERSION"""
    return Response({
        'labels': [],
        'consumption': [],
        'production': []
    })

@api_view(['POST'])
def create_optimization(request):
    """Create energy optimization - STUB VERSION"""
    return Response({'success': True, 'message': 'Optimization created (stub)'})

@api_view(['GET'])
def get_energy_forecasts(request):
    """Get energy forecasts - STUB VERSION"""
    return Response({'forecasts': []})

@api_view(['POST'])
def submit_optimization_feedback(request):
    """Submit optimization feedback - STUB VERSION"""
    return Response({'success': True, 'message': 'Feedback submitted (stub)'})

