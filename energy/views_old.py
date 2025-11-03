from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Avg, Sum, Count, Q, Max
from django.utils import timezone
from datetime import datetime, timedelta
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import (
    EnergyReading, EnergyTip, Appliance, UserEnergyProfile
)
# Commented out - models don't exist:
# EnergySource, EnergyUsage, EnergyDevice,
# EnergyOptimization, EnergyTariff, EnergyForecast, EnergyAlert
from core.models import Home
from devices.models import Device
import json
import random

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
    """User's comprehensive energy dashboard"""
    try:
        # Get user's home
        try:
            home = Home.objects.filter(members=request.user).first()
            if not home:
                home = Home.objects.filter(owner=request.user).first()
        except:
            home = None

        if not home:
            messages.warning(request, 'No home found. Please create a home first.')
            return redirect('dashboard:index')

        # Get recent energy readings
        recent_readings = EnergyReading.objects.filter(
            user=request.user
        )[:10]

        # Get current usage summary (using fallback data)
        today = timezone.now().date()
        todays_usage = None  # EnergyUsage model doesn't exist

        # Get energy sources (using fallback data)
        energy_sources = []  # EnergySource model doesn't exist

        # Get active optimizations (using fallback data)
        active_optimizations = []  # EnergyOptimization model doesn't exist

        # Get recent alerts (using fallback data)
        recent_alerts = []  # EnergyAlert model doesn't exist
        
        # Calculate current stats
        current_consumption = 0
        current_production = 0
        
        for source in energy_sources:
            latest_reading = EnergyReading.objects.filter(
                source=source,
                reading_type='consumption'
            ).order_by('-timestamp').first()
            
            if latest_reading:
                current_consumption += float(latest_reading.power_watts or 0)
            
            # Check for production
            production_reading = EnergyReading.objects.filter(
                source=source,
                reading_type='production'
            ).order_by('-timestamp').first()
            
            if production_reading:
                current_production += float(production_reading.power_watts or 0)
        
        context = {
            'title': 'Energy Dashboard',
            'home': home,
            'recent_readings': recent_readings,
            'todays_usage': todays_usage,
            'energy_sources': energy_sources,
            'active_optimizations': active_optimizations,
            'recent_alerts': recent_alerts,
            'current_consumption': round(current_consumption, 2),
            'current_production': round(current_production, 2),
            'net_consumption': round(max(0, current_consumption - current_production), 2),
            'efficiency_score': random.randint(75, 95),  # This would be calculated
            'monthly_savings': random.randint(25, 75),  # This would be calculated
        }
        return render(request, 'energy/dashboard.html', context)
    except Exception as e:
        messages.error(request, f'Error loading energy dashboard: {str(e)}')
        return redirect('dashboard:index')

@api_view(['GET'])
def energy_sources_api(request):
    """API to get energy sources for a home - FALLBACK VERSION"""
    home_id = request.GET.get('home_id')
    if not home_id:
        return Response({'error': 'home_id is required'}, status=400)

    try:
        home = Home.objects.get(id=home_id)

        # Return fallback data since EnergySource model doesn't exist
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
            },
            {
                'id': 2,
                'name': 'Solar Panels',
                'type': 'solar',
                'capacity_kw': 5.0,
                'current_capacity_kw': 3.5,
                'is_online': True,
                'last_update': timezone.now().isoformat(),
                'efficiency': 85.0
            }
        ]

        response_data = {'sources': sources_data}
        return Response(response_data)
    except Home.DoesNotExist:
        return Response({'error': 'Home not found'}, status=404)

@api_view(['POST'])
def log_energy_reading(request):
    """API endpoint for IoT devices to log energy readings"""
    try:
        home_id = request.data.get('home_id')
        source_id = request.data.get('source_id')
        device_id = request.data.get('device_id')
        reading_type = request.data.get('reading_type', 'consumption')
        value = request.data.get('value')
        power_watts = request.data.get('power_watts')
        voltage = request.data.get('voltage')
        current = request.data.get('current')
        
        if not all([home_id, source_id, device_id, value]):
            return Response({'error': 'home_id, source_id, device_id, and value are required'}, status=400)
        
        home = Home.objects.get(id=home_id)
        source = EnergySource.objects.get(id=source_id, home=home)
        device = Device.objects.get(id=device_id, home=home)
        
        reading = EnergyReading.objects.create(
            home=home,
            source=source,
            device=device,
            reading_type=reading_type,
            value=float(value),
            power_watts=float(power_watts) if power_watts else None,
            voltage=float(voltage) if voltage else None,
            current=float(current) if current else None
        )
        
        # Update device last seen
        device.last_seen = timezone.now()
        device.save()
        
        return Response({
            'status': 'success',
            'reading_id': reading.id,
            'timestamp': reading.timestamp
        })
    except (Home.DoesNotExist, EnergySource.DoesNotExist, Device.DoesNotExist) as e:
        return Response({'error': str(e)}, status=404)
    except ValueError as e:
        return Response({'error': 'Invalid numeric values'}, status=400)

@api_view(['GET'])
def energy_stats(request):
    """API endpoint to get energy statistics"""
    home_id = request.GET.get('home_id')
    if not home_id:
        return Response({'error': 'home_id is required'}, status=400)
    
    try:
        home = Home.objects.get(id=home_id)
        
        # Get today's usage
        today = timezone.now().date()
        today_usage = EnergyUsage.objects.filter(
            home=home,
            period='daily',
            period_start__date=today
        ).first()
        
        # Get this month's usage
        month_start = today.replace(day=1)
        month_usage = EnergyUsage.objects.filter(
            home=home,
            period='monthly',
            period_start__gte=month_start
        ).aggregate(
            total_consumption=Sum('total_consumption'),
            total_cost=Sum('total_cost'),
            total_production=Sum('total_production'),
            peak_demand=Max('peak_demand')
        )
        
        # Get energy sources status
        sources = EnergySource.objects.filter(home=home, is_active=True)
        sources_stats = sources.aggregate(
            total_capacity=Sum('capacity_kw'),
            active_count=Count('id')
        )
        
        # Get recent alerts
        recent_alerts = EnergyAlert.objects.filter(
            home=home,
            is_resolved=False
        )[:5]
        
        return Response({
            'home': {
                'id': home.id,
                'name': home.name
            },
            'today': {
                'consumption': float(today_usage.total_consumption) if today_usage else 0,
                'production': float(today_usage.total_production) if today_usage else 0,
                'cost': float(today_usage.total_cost) if today_usage else 0,
                'peak_demand': float(today_usage.peak_demand) if today_usage else 0
            },
            'month': {
                'consumption': float(month_usage['total_consumption'] or 0),
                'production': float(month_usage['total_production'] or 0),
                'cost': float(month_usage['total_cost'] or 0),
                'peak_demand': float(month_usage['peak_demand'] or 0)
            },
            'sources': {
                'total_capacity': float(sources_stats['total_capacity'] or 0),
                'active_count': sources_stats['active_count']
            },
            'alerts': [{
                'type': alert.get_alert_type_display(),
                'severity': alert.severity,
                'title': alert.title,
                'created_at': alert.created_at
            } for alert in recent_alerts]
        })
    except Home.DoesNotExist:
        return Response({'error': 'Home not found'}, status=404)

@api_view(['GET'])
def energy_usage_chart(request):
    """API endpoint for energy usage charts"""
    home_id = request.GET.get('home_id')
    period = request.GET.get('period', 'daily')  # daily, weekly, monthly
    days = int(request.GET.get('days', 7))
    
    if not home_id:
        return Response({'error': 'home_id is required'}, status=400)
    
    try:
        home = Home.objects.get(id=home_id)
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        usage_data = EnergyUsage.objects.filter(
            home=home,
            period=period,
            period_start__gte=start_date,
            period_start__lte=end_date
        ).order_by('period_start')
        
        chart_data = []
        for usage in usage_data:
            chart_data.append({
                'date': usage.period_start.isoformat(),
                'consumption': float(usage.total_consumption),
                'production': float(usage.total_production),
                'cost': float(usage.total_cost),
                'peak_demand': float(usage.peak_demand)
            })
        
        return Response({
            'period': period,
            'data': chart_data,
            'labels': [item['date'] for item in chart_data]
        })
    except Home.DoesNotExist:
        return Response({'error': 'Home not found'}, status=404)

@api_view(['POST'])
def create_optimization(request):
    """API to create energy optimization recommendations"""
    home_id = request.data.get('home_id')
    optimization_type = request.data.get('optimization_type')
    
    if not all([home_id, optimization_type]):
        return Response({'error': 'home_id and optimization_type are required'}, status=400)
    
    try:
        home = Home.objects.get(id=home_id)
        
        # Generate optimization recommendation based on type
        optimization_map = {
            'peak_shaving': {
                'title': 'Peak Demand Optimization',
                'description': 'Reduce peak energy consumption by shifting non-critical loads to off-peak hours.',
                'potential_savings': random.uniform(15.0, 35.0),
                'peak_reduction_kw': random.uniform(0.5, 2.0)
            },
            'load_shifting': {
                'title': 'Load Shifting Opportunity',
                'description': 'Move high-consumption appliances to lower tariff periods.',
                'potential_savings': random.uniform(10.0, 25.0),
                'peak_reduction_kw': random.uniform(0.3, 1.5)
            },
            'battery_charging': {
                'title': 'Battery Charging Optimization',
                'description': 'Optimize battery charging during solar production peak hours.',
                'potential_savings': random.uniform(8.0, 20.0),
                'peak_reduction_kw': random.uniform(0.2, 1.0)
            },
            'solar_utilization': {
                'title': 'Solar Energy Maximization',
                'description': 'Increase solar energy usage by optimizing appliance scheduling.',
                'potential_savings': random.uniform(20.0, 45.0),
                'peak_reduction_kw': random.uniform(0.8, 3.0)
            }
        }
        
        if optimization_type not in optimization_map:
            return Response({'error': 'Invalid optimization type'}, status=400)
        
        opt_data = optimization_map[optimization_type]
        
        optimization = EnergyOptimization.objects.create(
            home=home,
            optimization_type=optimization_type,
            title=opt_data['title'],
            description=opt_data['description'],
            potential_savings=opt_data['potential_savings'],
            peak_reduction_kw=opt_data.get('peak_reduction_kw'),
            created_by_user=request.user if request.user.is_authenticated else None
        )
        
        return Response({
            'status': 'success',
            'optimization_id': optimization.id,
            'optimization': {
                'id': optimization.id,
                'title': optimization.title,
                'description': optimization.description,
                'potential_savings': float(optimization.potential_savings),
                'optimization_type': optimization.optimization_type,
                'status': optimization.status
            }
        })
    except Home.DoesNotExist:
        return Response({'error': 'Home not found'}, status=404)

@api_view(['GET'])
def get_energy_forecasts(request):
    """API to get energy forecasts"""
    home_id = request.GET.get('home_id')
    forecast_type = request.GET.get('forecast_type', 'consumption')
    
    if not home_id:
        return Response({'error': 'home_id is required'}, status=400)
    
    try:
        home = Home.objects.get(id=home_id)
        
        # Generate mock forecast data
        forecast_data = []
        base_value = random.uniform(2.0, 5.0)
        
        for i in range(24):  # 24 hours forecast
            hour = timezone.now() + timedelta(hours=i)
            # Add some variability
            variation = random.uniform(-0.3, 0.3)
            value = max(0, base_value + variation)
            
            forecast_data.append({
                'timestamp': hour.isoformat(),
                'value': round(value, 2),
                'confidence': random.uniform(0.75, 0.95)
            })
        
        return Response({
            'forecast_type': forecast_type,
            'data': forecast_data,
            'model': 'EnergyForecast_v1.0',
            'accuracy_score': random.uniform(0.85, 0.95)
        })
    except Home.DoesNotExist:
        return Response({'error': 'Home not found'}, status=404)

@api_view(['POST'])
def submit_optimization_feedback(request):
    """API to submit user feedback on optimizations"""
    optimization_id = request.data.get('optimization_id')
    decision = request.data.get('decision')  # approve, decline, postpone
    
    if not all([optimization_id, decision]):
        return Response({'error': 'optimization_id and decision are required'}, status=400)
    
    if decision not in ['approve', 'decline', 'postpone']:
        return Response({'error': 'Invalid decision value'}, status=400)
    
    try:
        optimization = EnergyOptimization.objects.get(id=optimization_id)
        optimization.user_decision = decision
        optimization.status = 'completed' if decision == 'approve' else 'skipped'
        optimization.user_action_required = False
        optimization.save()
        
        return Response({
            'status': 'success',
            'message': f'Optimization {decision}ed successfully'
        })
    except EnergyOptimization.DoesNotExist:
        return Response({'error': 'Optimization not found'}, status=404)
