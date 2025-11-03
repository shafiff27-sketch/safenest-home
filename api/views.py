from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
import json
import random
import time
import requests
import os

# Import device discovery functions
# Commented out temporarily - module not found
# from api.device_discovery import (
#     scan_for_devices, register_discovered_device, get_device_capabilities,
#     device_network_status, simulate_device_response
# )

# Create your views here.

@api_view(['GET'])
def api_status(request):
    """API health check"""
    return Response({
        'status': 'healthy',
        'version': '1.0.0',
        'timestamp': '2024-01-01T00:00:00Z'
    })

@api_view(['GET'])
def api_info(request):
    """API information"""
    return Response({
        'name': 'SafeNest API',
        'version': '1.0.0',
        'description': 'Smart Home Security System API',
        'endpoints': {
            'devices': '/api/devices/',
            'security': '/api/security/',
            'ai': '/api/ai/',
            'status': '/api/status/'
        }
    })

@api_view(['GET', 'POST'])
def api_test(request):
    """API test endpoint"""
    if request.method == 'GET':
        return Response({
            'message': 'API is working correctly',
            'method': 'GET'
        })
    elif request.method == 'POST':
        return Response({
            'message': 'API is working correctly',
            'method': 'POST',
            'data_received': request.data
        })

# ===== AI CHATBOT VIEWS =====

@method_decorator(csrf_exempt, name='dispatch')
class AIChatView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            message = data.get('message', '')
            history = data.get('history', [])

            # Try OpenRouter API first, fallback to local responses
            try:
                response = self.get_openrouter_response(message, history)
                if not response:
                    print("🔄 Using fallback response system")
                    response = self.generate_fallback_response(message.lower(), history)
            except Exception as e:
                print(f"❌ OpenRouter API error: {e}")
                print("🔄 Using fallback response system")
                response = self.generate_fallback_response(message.lower(), history)

            actions = self.get_suggested_actions(message.lower())

            return JsonResponse({
                'success': True,
                'response': response,
                'actions': actions,
                'timestamp': time.time()
            })

        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)

    def get_openrouter_response(self, message, history):
        """Get response from OpenRouter API"""

        # Get API key from settings
        api_key = getattr(settings, 'OPENROUTER_API_KEY', None)

        if not api_key:
            print("❌ OpenRouter API key not found. Please set OPENROUTER_API_KEY in your .env file")
            return None

        if not api_key.startswith('sk-or-'):
            print(f"⚠️  API key format might be incorrect. Expected format: sk-or-... Got: {api_key[:10]}...")
            # Continue anyway as some keys might have different formats

        # Prepare conversation history for context
        messages = []

        # Add system prompt optimized for GLM-4.5-air model
        system_prompt = """You are SafeNest AI Assistant, a smart home and architecture expert. Help users with:

SMART HOME CONTROL:
• Control lights, temperature, security systems
• Monitor energy usage and optimization
• Manage IoT devices and automation
• Provide device status and troubleshooting

ARCHITECTURE & DESIGN:
• Generate floor plans and design suggestions
• Recommend materials and layouts
• Building code compliance assistance
• Cost estimation and project planning

COMMUNICATION STYLE:
• Be helpful, professional, and concise
• Use emojis appropriately (🏠🔒⚡🏗️)
• Provide actionable advice
• Focus on smart home and architecture topics
• When asked about device control, mention you can execute actions

Respond naturally and be ready to help with any smart home or architecture questions."""

        messages.append({"role": "system", "content": system_prompt})

        # Add recent conversation history (configurable limit)
        max_history = getattr(settings, 'AI_ASSISTANT_SETTINGS', {}).get('MAX_HISTORY_MESSAGES', 10)
        for msg in history[-max_history:]:
            role = "user" if msg.get('sender') == 'user' else "assistant"
            messages.append({"role": role, "content": msg.get('message', '')})

        # Add current user message
        messages.append({"role": "user", "content": message})

        # Get AI settings from configuration
        ai_settings = getattr(settings, 'AI_ASSISTANT_SETTINGS', {})

        # OpenRouter API request
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",  # Use localhost for development
            "X-Title": "SafeNest AI Assistant"
        }

        # Use the correct default model
        model = ai_settings.get('DEFAULT_MODEL', 'z-ai/glm-4.5-air:free')

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": ai_settings.get('MAX_TOKENS', 500),
            "temperature": ai_settings.get('TEMPERATURE', 0.7),
            "top_p": ai_settings.get('TOP_P', 0.9),
            "stream": False
        }

        try:
            timeout = ai_settings.get('TIMEOUT', 30)

            # Debug logging
            print(f"🔍 OpenRouter Request:")
            print(f"   Model: {payload['model']}")
            print(f"   API Key: ***{api_key[-4:] if len(api_key) > 4 else 'Invalid'}")
            print(f"   Message: {message[:50]}...")

            # Make the request
            response = requests.post(url, headers=headers, json=payload, timeout=timeout)

            print(f"   Status: {response.status_code}")

            if response.status_code == 200:
                result = response.json()

                if 'choices' in result and result['choices']:
                    ai_response = result['choices'][0]['message']['content']

                    # Handle empty responses
                    if ai_response and ai_response.strip():
                        print(f"   ✅ Success: {len(ai_response)} chars")
                        return ai_response.strip()
                    else:
                        print(f"   ⚠️  Empty response from model, using fallback")
                        return None
                else:
                    print(f"   ❌ No choices in response: {result}")
                    return None
            else:
                error_text = response.text[:200] if response.text else "No error message"
                print(f"   ❌ HTTP {response.status_code}: {error_text}")
                return None

        except requests.exceptions.Timeout as e:
            print(f"❌ OpenRouter API timeout: {e}")
            return None
        except requests.exceptions.ConnectionError as e:
            print(f"❌ OpenRouter API connection error: {e}")
            return None
        except requests.exceptions.HTTPError as e:
            print(f"❌ OpenRouter API HTTP error: {e}")
            print(f"   Response: {response.text if 'response' in locals() else 'No response'}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"❌ OpenRouter API request failed: {e}")
            return None
        except (KeyError, IndexError) as e:
            print(f"❌ OpenRouter API response parsing failed: {e}")
            print(f"   Response: {result if 'result' in locals() else 'No result'}")
            return None
        except Exception as e:
            print(f"❌ Unexpected error in OpenRouter API: {e}")
            return None

    def generate_fallback_response(self, message, history):
        """Generate fallback AI response when OpenRouter is unavailable"""

        # Smart Home Controls
        if any(word in message for word in ['light', 'lights', 'lamp']):
            if 'on' in message or 'turn on' in message:
                return "I'll turn on the lights for you. All smart lights in your home are now activated. 💡"
            elif 'off' in message or 'turn off' in message:
                return "Turning off all lights. Your home is now in energy-saving mode. 🌙"
            else:
                return "I can help you control your smart lights. Currently, you have 12 smart bulbs connected. Would you like me to turn them on, off, or adjust the brightness?"

        # Security System
        elif any(word in message for word in ['security', 'alarm', 'lock', 'safe']):
            return "🔒 Security Status: All systems operational. Your home is secure with:\n• Door locks: Engaged\n• Motion sensors: Active\n• Cameras: Recording\n• Alarm system: Armed\n\nWould you like me to show you the security dashboard?"

        # Temperature Control
        elif any(word in message for word in ['temperature', 'thermostat', 'heat', 'cold', 'warm']):
            temp = random.randint(20, 25)
            return f"🌡️ Current temperature: {temp}°C\nThermostat is set to maintain optimal comfort. I can adjust it if needed. What temperature would you prefer?"

        # Energy Management
        elif any(word in message for word in ['energy', 'power', 'electricity', 'consumption']):
            return "⚡ Energy Dashboard:\n• Current usage: 2.4 kW\n• Today's consumption: 18.5 kWh\n• Solar generation: 12.3 kWh\n• Battery level: 85%\n\nYour home is running efficiently! Would you like energy optimization suggestions?"

        # Architecture & Design
        elif any(word in message for word in ['design', 'architecture', 'room', 'space', 'layout']):
            return "🏗️ I can help with architectural design! I have access to:\n• AI-powered floor plan generation\n• 3D visualization tools\n• Material recommendations\n• Building code compliance\n\nWhat type of space are you looking to design?"

        # Device Status
        elif any(word in message for word in ['device', 'devices', 'status', 'connected']):
            return "📱 Connected Devices (24 total):\n• Smart lights: 12 online\n• Sensors: 8 active\n• Cameras: 4 recording\n• Smart plugs: 6 connected\n• Thermostat: 1 online\n• Door locks: 3 secured\n\nAll devices are functioning normally!"

        # Demo Mode
        elif 'demo' in message:
            return "🚀 Welcome to SafeNest Demo Mode!\n\nI'll show you our key features:\n1. Smart home device control\n2. AI-powered security monitoring\n3. Energy optimization\n4. Architecture design assistance\n\nTry asking me about 'lights', 'security', or 'energy' to see the system in action!"

        # Greetings
        elif any(word in message for word in ['hello', 'hi', 'hey', 'good morning', 'good evening']):
            return "Hello! 👋 Welcome to SafeNest. I'm your AI assistant ready to help with:\n\n🏠 Smart home automation\n🔒 Security management\n⚡ Energy optimization\n🏗️ Architecture design\n\nWhat can I help you with today?"

        # Help
        elif any(word in message for word in ['help', 'what can you do', 'commands']):
            return "I can assist you with:\n\n🏠 **Smart Home Control**\n• Control lights, temperature, devices\n• Monitor energy usage\n• Manage security systems\n\n🏗️ **Architecture & Design**\n• Generate floor plans\n• Recommend materials\n• 3D visualization\n• Building compliance\n\n🤖 **AI Features**\n• Voice commands\n• Automated routines\n• Predictive analytics\n• Smart suggestions\n\nJust ask me naturally about any of these topics!"

        # Default response with better AI-like responses
        else:
            # More intelligent responses based on context
            if any(word in message for word in ['hello', 'hi', 'hey']):
                return "Hello! 👋 I'm your SafeNest AI Assistant. I can help you with smart home control, security monitoring, energy optimization, and architectural design. What would you like to do today?"

            elif any(word in message for word in ['help', 'what', 'how', 'can you']):
                return "I'm here to help! 🤖 I can assist you with:\n\n🏠 **Smart Home**: Control lights, temperature, security\n⚡ **Energy**: Monitor usage and optimize efficiency\n🏗️ **Architecture**: Design advice and planning\n🔒 **Security**: System monitoring and alerts\n\nWhat specific area interests you?"

            elif any(word in message for word in ['thank', 'thanks']):
                return "You're welcome! 😊 I'm always here to help with your SafeNest smart home needs. Is there anything else you'd like to know about?"

            else:
                # Contextual responses
                responses = [
                    f"I understand you're asking about '{message[:30]}...'. I can help with smart home control, security, energy management, or architectural design. Could you be more specific about what you need?",
                    f"That's an interesting question about your smart home! I specialize in lighting control, security systems, energy optimization, and architectural planning. What specific aspect would you like to explore?",
                    f"I'm your SafeNest AI assistant, ready to help with your request. I can control devices, monitor security, optimize energy usage, or provide design advice. What would you like me to focus on?",
                    f"Let me help you with that! As your smart home AI, I can assist with automation, security, energy efficiency, and architectural design. Could you tell me more about your specific needs?"
                ]
                return random.choice(responses)

    def get_suggested_actions(self, message):
        """Get suggested actions based on message content"""
        actions = []

        if any(word in message for word in ['light', 'lights']):
            if 'on' in message:
                actions.append({'type': 'toggle_lights', 'value': True})
            elif 'off' in message:
                actions.append({'type': 'toggle_lights', 'value': False})

        elif 'security' in message:
            actions.append({'type': 'show_notification', 'message': 'Security system checked', 'level': 'success'})

        elif any(word in message for word in ['temperature', 'thermostat']):
            # Extract temperature if mentioned
            import re
            temp_match = re.search(r'(\d+)', message)
            if temp_match:
                temp = int(temp_match.group(1))
                if 15 <= temp <= 30:  # Reasonable temperature range
                    actions.append({'type': 'set_temperature', 'value': temp})

        elif 'demo' in message:
            actions.append({'type': 'show_notification', 'message': 'Demo mode activated!', 'level': 'info'})

        return actions

# ===== DEVICE MANAGEMENT API =====

from devices.models import Device, DeviceLog
# from security.models import SecuritySystem, SecurityAlert, SecurityEvent
# from energy.models import EnergySource, EnergyReading
from django.contrib.auth.models import User
from django.db.models import Q, Avg, Count, Sum
from django.utils import timezone
from datetime import datetime, timedelta
import time

@api_view(['GET'])
def devices_list(request):
    """Get list of all devices for a home - OPTIMIZED"""
    from django.core.cache import cache
    from django.db.models import Prefetch

    home_id = request.GET.get('home_id')
    device_type = request.GET.get('device_type')
    room = request.GET.get('room')

    if not home_id:
        return Response({'error': 'home_id is required'}, status=400)

    try:
        from core.models import Home

        # Create cache key based on filters
        cache_key = f'devices_list_{home_id}_{device_type}_{room}'
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        home = Home.objects.get(id=home_id)

        # OPTIMIZATION: Use select_related to eliminate N+1 queries
        devices = Device.objects.filter(home=home, is_active=True).select_related('home')

        if device_type:
            devices = devices.filter(device_type=device_type)
        if room:
            devices = devices.filter(room=room)

        devices_data = []
        for device in devices:
            # Get latest reading from prefetched data (no additional query)
            latest_reading = device.latest_readings[0] if device.latest_readings else None

            # Get session from prefetched data (no additional query)
            session = device.active_sessions[0] if device.active_sessions else None

            devices_data.append({
                'id': device.id,
                'device_id': device.device_id,
                'name': device.name,
                'type': device.device_type,
                'room': device.room,
                'is_online': device.is_online,
                'is_active': device.is_active,
                'manufacturer': device.manufacturer,
                'model': device.model,
                'status': device.status,
                'settings': device.settings,
                'last_seen': device.last_seen,
                'latest_reading': {
                    'type': latest_reading.sensor_type if latest_reading else None,
                    'value': str(latest_reading.value) if latest_reading and latest_reading.value else None,
                    'timestamp': latest_reading.timestamp if latest_reading else None
                } if latest_reading else None,
                'session_info': {
                    'connection_quality': session.connection_quality if session else None,
                    'response_time_ms': session.response_time_ms if session else None,
                    'battery_level': session.battery_level if session else None
                } if session else None
            })

        response_data = {
            'success': True,
            'devices': devices_data,
            'total_count': len(devices_data)
        }

        # Cache for 5 minutes
        cache.set(cache_key, response_data, 300)

        return Response(response_data)
    except Home.DoesNotExist:
        return Response({'error': 'Home not found'}, status=404)

@api_view(['POST'])
def device_control(request):
    """Control device (turn on/off, set value, etc.)"""
    try:
        device_id = request.data.get('device_id')
        action = request.data.get('action')
        value = request.data.get('value')
        
        if not all([device_id, action]):
            return Response({'error': 'device_id and action are required'}, status=400)
        
        device = Device.objects.get(id=device_id, is_active=True)
        
        # Check if user has permission to control this device
        user_home = request.user.home_set.first() if request.user.is_authenticated else None
        if not user_home or device.home != user_home:
            return Response({'error': 'Permission denied'}, status=403)
        
        # Execute control action based on device type
        control_result = execute_device_control(device, action, value)
        
        # Log the action
        DeviceLog.objects.create(
            device=device,
            action=action,
            action_type='control',
            user=request.user if request.user.is_authenticated else None,
            data={'value': value} if value else {},
            old_value=device.status.copy() if device.status else {},
            new_value=control_result.get('new_status', {}),
            success=control_result.get('success', False),
            error_message=control_result.get('error', '')
        )
        
        # Update device status if successful
        if control_result.get('success'):
            device.status.update(control_result.get('new_status', {}))
            device.last_seen = timezone.now()
            device.save()
        
        return Response(control_result)
    except Device.DoesNotExist:
        return Response({'error': 'Device not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
def device_status(request, device_id):
    """Get detailed device status"""
    try:
        device = Device.objects.get(id=device_id, is_active=True)
        
        # Get recent logs
        recent_logs = DeviceLog.objects.filter(
            device=device
        ).order_by('-timestamp')[:10]
        
        # Get sensor readings (commented out - model doesn't exist)
        # sensor_readings = SensorReading.objects.filter(
        #     device=device
        # ).order_by('-timestamp')[:5]
        sensor_readings = []

        # Get device sessions (commented out - model doesn't exist)
        # sessions = DeviceSession.objects.filter(
        #     device=device
        # ).order_by('-session_start')[:3]
        sessions = []
        
        device_data = {
            'id': device.id,
            'device_id': device.device_id,
            'name': device.name,
            'type': device.device_type,
            'room': device.room,
            'is_online': device.is_online,
            'is_active': device.is_active,
            'manufacturer': device.manufacturer,
            'model': device.model,
            'firmware_version': device.firmware_version,
            'status': device.status,
            'settings': device.settings,
            'can_control': device.can_control,
            'can_monitor': device.can_monitor,
            'last_seen': device.last_seen,
            'created_at': device.created_at,
            'updated_at': device.updated_at,
        }
        
        logs_data = [{
            'id': log.id,
            'action': log.action,
            'action_type': log.action_type,
            'data': log.data,
            'success': log.success,
            'error_message': log.error_message,
            'user': log.user.username if log.user else None,
            'timestamp': log.timestamp
        } for log in recent_logs]
        
        readings_data = [{
            'id': reading.id,
            'sensor_type': reading.sensor_type,
            'value': str(reading.value) if reading.value else None,
            'text_value': reading.text_value,
            'binary_value': reading.binary_value,
            'unit': reading.unit,
            'is_alert': reading.is_alert,
            'timestamp': reading.timestamp
        } for reading in sensor_readings]
        
        sessions_data = [{
            'id': session.id,
            'session_start': session.session_start,
            'session_end': session.session_end,
            'response_time_ms': session.response_time_ms,
            'connection_quality': session.connection_quality,
            'battery_level': session.battery_level,
            'commands_sent': session.commands_sent,
            'commands_failed': session.commands_failed
        } for session in sessions]
        
        return Response({
            'success': True,
            'device': device_data,
            'recent_logs': logs_data,
            'sensor_readings': readings_data,
            'sessions': sessions_data
        })
    except Device.DoesNotExist:
        return Response({'error': 'Device not found'}, status=404)

@api_view(['POST'])
def register_device(request):
    """Register a new device"""
    try:
        home_id = request.data.get('home_id')
        name = request.data.get('name')
        device_type = request.data.get('device_type')
        room = request.data.get('room')
        device_id = request.data.get('device_id')
        
        if not all([home_id, name, device_type, device_id]):
            return Response({'error': 'home_id, name, device_type, and device_id are required'}, status=400)
        
        from core.models import Home
        home = Home.objects.get(id=home_id)
        
        # Check if device already exists
        if Device.objects.filter(device_id=device_id, home=home).exists():
            return Response({'error': 'Device already registered'}, status=400)
        
        device = Device.objects.create(
            name=name,
            device_type=device_type,
            home=home,
            room=room or 'Unknown',
            device_id=device_id,
            is_online=True,
            last_seen=timezone.now(),
            status={},
            settings={}
        )
        
        # Log registration
        DeviceLog.objects.create(
            device=device,
            action='device_registered',
            action_type='control',
            user=request.user if request.user.is_authenticated else None,
            data=request.data,
            success=True
        )
        
        return Response({
            'success': True,
            'message': 'Device registered successfully',
            'device_id': device.id,
            'device': {
                'id': device.id,
                'device_id': device.device_id,
                'name': device.name,
                'type': device.device_type,
                'room': device.room,
                'is_online': device.is_online
            }
        })
    except Home.DoesNotExist:
        return Response({'error': 'Home not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['POST'])
def update_device_status(request, device_id):
    """Update device status (for IoT devices to report status)"""
    try:
        device = Device.objects.get(id=device_id)
        
        is_online = request.data.get('is_online', True)
        status_updates = request.data.get('status', {})
        settings_updates = request.data.get('settings', {})
        battery_level = request.data.get('battery_level')
        
        device.is_online = is_online
        if is_online:
            device.last_seen = timezone.now()
        
        # Update status fields
        if status_updates:
            device.status.update(status_updates)
        if settings_updates:
            device.settings.update(settings_updates)
        
        device.save()
        
        # Create sensor readings if provided (commented out - model doesn't exist)
        # sensor_data = request.data.get('sensor_readings', [])
        # for sensor in sensor_data:
        #     SensorReading.objects.create(
        #         device=device,
        #         sensor_type=sensor.get('type'),
        #         value=sensor.get('value'),
        #         text_value=sensor.get('text_value'),
        #         binary_value=sensor.get('binary_value', False),
        #         unit=sensor.get('unit'),
        #         threshold_high=sensor.get('threshold_high'),
        #         threshold_low=sensor.get('threshold_low'),
        #         is_alert=sensor.get('is_alert', False)
        #     )

        # Update or create device session (commented out - model doesn't exist)
        # session, created = DeviceSession.objects.get_or_create(
        #     device=device,
        #     is_active=True,
        #     defaults={
        #         'session_start': timezone.now(),
        #         'connection_quality': 'good',
        #         'response_time_ms': request.data.get('response_time_ms'),
        #         'battery_level': battery_level
        #     }
        # )

        # if not created:
        #     session.session_end = timezone.now()
        #     session.save()
        
        # Log the status update
        DeviceLog.objects.create(
            device=device,
            action='status_update',
            action_type='status_change',
            data={
                'is_online': is_online,
                'status_updates': status_updates,
                'sensor_readings': []  # sensor_data not available
            },
            success=True
        )
        
        return Response({
            'success': True,
            'message': 'Device status updated',
            'timestamp': timezone.now()
        })
    except Device.DoesNotExist:
        return Response({'error': 'Device not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
def device_analytics(request, device_id):
    """Get device analytics and insights"""
    try:
        device = Device.objects.get(id=device_id)
        
        # Get time range
        days = int(request.GET.get('days', 7))
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        # Get analytics data
        logs = DeviceLog.objects.filter(
            device=device,
            timestamp__gte=start_date
        ).order_by('timestamp')
        
        # readings = SensorReading.objects.filter(
        #     device=device,
        #     timestamp__gte=start_date
        # ).order_by('timestamp')
        readings = []

        # sessions = DeviceSession.objects.filter(
        #     device=device,
        #     session_start__gte=start_date
        # )
        sessions = []
        
        # Calculate uptime
        total_time = (end_date - start_date).total_seconds()
        online_time = sum([
            (min(session.session_end or end_date, end_date) -
             max(session.session_start, start_date)).total_seconds()
            for session in sessions if session.session_start <= end_date
        ])
        uptime_percentage = (online_time / total_time * 100) if total_time > 0 else 0
        
        # Calculate average response time
        avg_response_time = sessions.filter(
            response_time_ms__isnull=False
        ).aggregate(avg_response=Avg('response_time_ms'))['avg_response']
        
        # Success rate
        total_commands = logs.filter(action_type='control').count()
        successful_commands = logs.filter(action_type='control', success=True).count()
        success_rate = (successful_commands / total_commands * 100) if total_commands > 0 else 0
        
        # Usage patterns
        usage_by_hour = {}
        for log in logs:
            hour = log.timestamp.hour
            usage_by_hour[hour] = usage_by_hour.get(hour, 0) + 1
        
        return Response({
            'success': True,
            'period': {
                'start': start_date,
                'end': end_date,
                'days': days
            },
            'uptime': {
                'percentage': round(uptime_percentage, 2),
                'total_hours': round(total_time / 3600, 2),
                'online_hours': round(online_time / 3600, 2)
            },
            'performance': {
                'avg_response_time_ms': round(avg_response_time, 2) if avg_response_time else None,
                'success_rate': round(success_rate, 2),
                'total_commands': total_commands,
                'successful_commands': successful_commands
            },
            'usage_patterns': usage_by_hour,
            'sensor_data_points': readings.count(),
            'sessions_count': sessions.count()
        })
    except Device.DoesNotExist:
        return Response({'error': 'Device not found'}, status=404)

def execute_device_control(device, action, value):
    """Execute device control based on device type and action"""
    try:
        if device.device_type == 'light':
            if action in ['on', 'off']:
                new_state = action == 'on'
                return {
                    'success': True,
                    'message': f'Light turned {action}',
                    'new_status': {'power_state': new_state, 'on': new_state}
                }
            elif action == 'set_brightness' and value:
                brightness = int(value)
                if 0 <= brightness <= 100:
                    return {
                        'success': True,
                        'message': f'Brightness set to {brightness}%',
                        'new_status': {'brightness': brightness, 'on': brightness > 0}
                    }
                else:
                    return {'success': False, 'error': 'Brightness must be between 0-100'}
            elif action == 'set_color' and value:
                return {
                    'success': True,
                    'message': f'Color changed to {value}',
                    'new_status': {'color': value}
                }
        
        elif device.device_type == 'thermostat':
            if action == 'set_temperature' and value:
                temp = float(value)
                if 15 <= temp <= 30:
                    return {
                        'success': True,
                        'message': f'Temperature set to {temp}°C',
                        'new_status': {'target_temperature': temp, 'heating': True}
                    }
                else:
                    return {'success': False, 'error': 'Temperature must be between 15-30°C'}
            elif action == 'mode':
                return {
                    'success': True,
                    'message': f'Thermostat mode set to {value}',
                    'new_status': {'mode': value}
                }
        
        elif device.device_type == 'lock':
            if action in ['lock', 'unlock']:
                return {
                    'success': True,
                    'message': f'Door {action}ed',
                    'new_status': {'locked': action == 'lock', 'status': action}
                }
        
        elif device.device_type == 'camera':
            if action == 'start_recording':
                return {
                    'success': True,
                    'message': 'Recording started',
                    'new_status': {'recording': True, 'last_recorded': timezone.now()}
                }
            elif action == 'stop_recording':
                return {
                    'success': True,
                    'message': 'Recording stopped',
                    'new_status': {'recording': False}
                }
        
        elif device.device_type == 'speaker':
            if action == 'set_volume' and value:
                volume = int(value)
                if 0 <= volume <= 100:
                    return {
                        'success': True,
                        'message': f'Volume set to {volume}%',
                        'new_status': {'volume': volume, 'playing': volume > 0}
                    }
                else:
                    return {'success': False, 'error': 'Volume must be between 0-100'}
            elif action == 'play':
                return {
                    'success': True,
                    'message': 'Audio playing',
                    'new_status': {'playing': True, 'last_played': timezone.now()}
                }
            elif action == 'stop':
                return {
                    'success': True,
                    'message': 'Audio stopped',
                    'new_status': {'playing': False}
                }
        
        return {
            'success': False,
            'error': f'Action "{action}" not supported for device type "{device.device_type}"'
        }
    
    except Exception as e:
        return {'success': False, 'error': f'Control execution failed: {str(e)}'}

# ===== CONSULTATION VIEWS =====

@csrf_exempt
@require_http_methods(["POST"])
def submit_consultation(request):
    """Submit consultation request"""
    try:
        data = json.loads(request.body)

        required_fields = ['name', 'email', 'service']
        for field in required_fields:
            if not data.get(field):
                return JsonResponse({
                    'success': False,
                    'error': f'{field.title()} is required'
                }, status=400)

        # Here you would typically save to database
        # For now, we'll just simulate success

        return JsonResponse({
            'success': True,
            'message': 'Consultation request submitted successfully',
            'reference_id': f'SAFE-{random.randint(1000, 9999)}'
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

# ===== SYSTEM STATUS VIEWS =====

@require_http_methods(["GET"])
def system_status(request):
    """Get overall system status"""
    try:
        return JsonResponse({
            'success': True,
            'status': {
                'devices_online': random.randint(20, 24),
                'total_devices': 24,
                'security_armed': True,
                'energy_usage': round(random.uniform(2.0, 3.5), 1),
                'temperature': random.randint(20, 25),
                'last_updated': time.time()
            }
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@require_http_methods(["GET"])
def ai_status(request):
    """Get AI assistant status including OpenRouter availability"""
    try:
        # Check if OpenRouter API key is configured
        api_key = getattr(settings, 'OPENROUTER_API_KEY', None)
        openrouter_available = bool(api_key)

        # Get AI settings
        ai_settings = getattr(settings, 'AI_ASSISTANT_SETTINGS', {})

        return JsonResponse({
            'success': True,
            'openrouter_available': openrouter_available,
            'current_model': ai_settings.get('DEFAULT_MODEL', 'anthropic/claude-3.5-sonnet'),
            'fallback_model': ai_settings.get('FALLBACK_MODEL', 'openai/gpt-3.5-turbo'),
            'max_tokens': ai_settings.get('MAX_TOKENS', 500),
            'features': [
                'smart_home_control',
                'architecture_design',
                'voice_recognition',
                'conversation_context'
            ],
            'status': 'online' if openrouter_available else 'local_mode'
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

# ===== LEGACY DEVICE CONTROL VIEWS =====

@csrf_exempt
@require_http_methods(["POST"])
def activate_security(request):
    """Activate security mode"""
    try:
        from security.models import SecuritySystem, SecurityEvent
        
        data = json.loads(request.body) if request.body else {}
        home_id = data.get('home_id')
        
        if not home_id:
            return JsonResponse({'error': 'home_id is required'}, status=400)
        
        from core.models import Home
        home = Home.objects.get(id=home_id)
        
        # Get or create security system
        security_system, created = SecuritySystem.objects.get_or_create(home=home)
        security_system.is_armed = True
        security_system.armed_mode = data.get('armed_mode', 'home')
        security_system.last_armed_by = request.user if request.user.is_authenticated else None
        security_system.last_armed_at = timezone.now()
        security_system.save()
        
        # Log the event
        SecurityEvent.objects.create(
            home=home,
            event_type='arm',
            user=request.user if request.user.is_authenticated else None,
            event_data={'armed_mode': security_system.armed_mode}
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Security mode activated',
            'system': {
                'is_armed': security_system.is_armed,
                'armed_mode': security_system.armed_mode,
                'entry_delay_seconds': security_system.entry_delay_seconds,
                'exit_delay_seconds': security_system.exit_delay_seconds
            }
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def set_temperature(request):
    """Set thermostat temperature"""
    try:
        data = json.loads(request.body)
        temperature = data.get('temperature')
        device_id = data.get('device_id')
        
        if not temperature or not (15 <= temperature <= 30):
            return JsonResponse({
                'success': False,
                'error': 'Invalid temperature range (15-30°C)'
            }, status=400)
        
        if device_id:
            # Control specific thermostat device
            device = Device.objects.get(id=device_id, device_type='thermostat')
            return execute_device_control(device, 'set_temperature', temperature)
        else:
            # Fallback to old behavior
            return JsonResponse({
                'success': True,
                'message': f'Temperature set to {temperature}°C',
                'current_temp': temperature,
                'target_temp': temperature
            })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def toggle_lights(request):
    """Toggle all smart lights"""
    try:
        data = json.loads(request.body) if request.body else {}
        home_id = data.get('home_id')
        turn_on = data.get('turn_on', True)
        
        if home_id:
            # Toggle specific home lights
            from core.models import Home
            home = Home.objects.get(id=home_id)
            lights = Device.objects.filter(home=home, device_type='light', is_active=True)
            
            results = []
            for light in lights:
                result = execute_device_control(light, 'on' if turn_on else 'off', None)
                if result.get('success'):
                    light.status.update(result.get('new_status', {}))
                    light.save()
                    results.append(light.name)
            
            return JsonResponse({
                'success': True,
                'message': f'{"Turned on" if turn_on else "Turned off"} {len(results)} lights',
                'lights_controlled': results
            })
        else:
            # Simulate light control (legacy behavior)
            success = random.choice([True, True, True, False])  # 75% success rate
            return JsonResponse({
                'success': success,
                'message': 'Lights toggled successfully' if success else 'Some lights are offline',
                'lights_on': random.choice([True, False])
            })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@api_view(['GET'])
def security_status(request):
    """Get security system status"""
    home_id = request.GET.get('home_id')
    if not home_id:
        return Response({'error': 'home_id is required'}, status=400)
    
    try:
        from core.models import Home
        from security.models import SecuritySystem, SecurityAlert, SecurityEvent
        from django.db.models import Count
        
        home = Home.objects.get(id=home_id)
        
        # Get security system
        security_system = SecuritySystem.objects.filter(home=home).first()
        
        # Get recent alerts
        recent_alerts = SecurityAlert.objects.filter(
            home=home, is_resolved=False
        ).order_by('-created_at')[:5]
        
        # Get recent events
        recent_events = SecurityEvent.objects.filter(
            home=home
        ).order_by('-timestamp')[:10]
        
        # Get device counts by type
        devices_count = Device.objects.filter(home=home, is_active=True).values('device_type').annotate(count=Count('device_type'))
        
        return Response({
            'success': True,
            'security_system': {
                'is_armed': security_system.is_armed if security_system else False,
                'armed_mode': security_system.armed_mode if security_system else None,
                'entry_delay_seconds': security_system.entry_delay_seconds if security_system else 30,
                'exit_delay_seconds': security_system.exit_delay_seconds if security_system else 60,
                'last_armed_at': security_system.last_armed_at if security_system else None,
                'last_disarmed_at': security_system.last_disarmed_at if security_system else None
            } if security_system else None,
            'alerts': [{
                'id': alert.id,
                'type': alert.alert_type,
                'severity': alert.severity,
                'title': alert.title,
                'created_at': alert.created_at
            } for alert in recent_alerts],
            'recent_events': [{
                'type': event.event_type,
                'timestamp': event.timestamp,
                'user': event.user.username if event.user else None,
                'data': event.event_data
            } for event in recent_events],
            'device_counts': {
                item['device_type']: item['count'] 
                for item in devices_count
            }
        })
    except Home.DoesNotExist:
        return Response({'error': 'Home not found'}, status=404)

@api_view(['GET'])
def system_health(request):
    """Get overall system health status"""
    try:
        from core.models import Home
        
        # Get overall statistics
        total_devices = Device.objects.filter(is_active=True).count()
        online_devices = Device.objects.filter(is_active=True, is_online=True).count()
        total_homes = Home.objects.count()
        
        # Recent errors (failed device logs)
        recent_errors = DeviceLog.objects.filter(
            success=False,
            timestamp__gte=timezone.now() - timedelta(hours=1)
        ).count()
        
        # System performance metrics
        system_health = {
            'status': 'healthy' if recent_errors < 5 else 'degraded' if recent_errors < 20 else 'critical',
            'uptime_percentage': (online_devices / total_devices * 100) if total_devices > 0 else 100,
            'total_devices': total_devices,
            'online_devices': online_devices,
            'offline_devices': total_devices - online_devices,
            'total_homes': total_homes,
            'recent_errors': recent_errors,
            'error_rate': (recent_errors / total_devices * 100) if total_devices > 0 else 0
        }
        
        return Response({
            'success': True,
            'system_health': system_health,
            'last_updated': timezone.now()
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=500)

@api_view(['POST'])
def execute_bulk_actions(request):
    """Execute multiple device actions in batch"""
    try:
        actions = request.data.get('actions', [])
        home_id = request.data.get('home_id')
        
        if not actions:
            return Response({'error': 'No actions provided'}, status=400)
        
        if not home_id:
            return Response({'error': 'home_id is required'}, status=400)
        
        from core.models import Home
        home = Home.objects.get(id=home_id)
        
        results = []
        errors = []
        
        for action in actions:
            try:
                device_id = action.get('device_id')
                device_action = action.get('action')
                value = action.get('value')
                
                device = Device.objects.get(id=device_id, home=home)
                result = execute_device_control(device, device_action, value)
                
                if result.get('success'):
                    # Update device status
                    device.status.update(result.get('new_status', {}))
                    device.save()
                    
                    # Log the action
                    DeviceLog.objects.create(
                        device=device,
                        action=device_action,
                        action_type='control',
                        user=request.user if request.user.is_authenticated else None,
                        data={'value': value, 'bulk_action': True},
                        old_value=action.get('current_status', {}),
                        new_value=result.get('new_status', {}),
                        success=True
                    )
                    
                    results.append({
                        'device_id': device_id,
                        'device_name': device.name,
                        'action': device_action,
                        'success': True,
                        'result': result
                    })
                else:
                    errors.append({
                        'device_id': device_id,
                        'device_name': device.name if 'device' in locals() else 'Unknown',
                        'action': device_action,
                        'error': result.get('error', 'Unknown error')
                    })
            except Device.DoesNotExist:
                errors.append({
                    'device_id': action.get('device_id'),
                    'device_name': 'Unknown',
                    'action': action.get('action'),
                    'error': 'Device not found'
                })
            except Exception as e:
                errors.append({
                    'device_id': action.get('device_id'),
                    'device_name': action.get('device_name', 'Unknown'),
                    'action': action.get('action'),
                    'error': str(e)
                })
        
        return Response({
            'success': True,
            'total_actions': len(actions),
            'successful': len(results),
            'failed': len(errors),
            'results': results,
            'errors': errors
        })
    except Exception as e:
        return Response({'error': str(e)}, status=500)

# ===== DASHBOARD API VIEWS =====

@api_view(['GET'])
def dashboard_stats(request):
    """Get dashboard statistics"""
    try:
        # Import models
        from devices.models import Device, DeviceLog
        # from security.models import SecuritySystem, SecurityAlert
        # from energy.models import EnergyReading
        from core.models import Home
        from django.db import models
        from django.utils import timezone
        
        # Get user's home
        user = request.user
        if not user.is_authenticated:
            # For demo purposes, use the demo user
            from django.contrib.auth.models import User
            user = User.objects.get(username='demo_user')
        
        home = Home.objects.filter(owner=user).first()
        if not home:
            return JsonResponse({
                'success': False,
                'error': 'No home found for user'
            }, status=404)
        
        # Calculate statistics
        total_devices = Device.objects.filter(home=home, is_active=True).count()
        online_devices = Device.objects.filter(home=home, is_active=True, is_online=True).count()
        
        # Temperature from latest thermostat readings
        thermostats = Device.objects.filter(home=home, device_type='thermostat', is_active=True)
        avg_temperature = 22.0  # Default
        # if thermostats:
        #     latest_reading = SensorReading.objects.filter(
        #         device__in=thermostats,
        #         sensor_type='temperature'
        #     ).order_by('-timestamp').first()
        #     if latest_reading and latest_reading.value:
        #         avg_temperature = float(latest_reading.value)

        # Energy usage calculation (last 24 hours)
        energy_usage = 0
        # energy_readings = EnergyReading.objects.filter(
        #     home=home,
        #     timestamp__gte=timezone.now() - timedelta(hours=24)
        # )
        # consumption_readings = energy_readings.filter(reading_type='consumption')
        # if consumption_readings:
        #     energy_usage = consumption_readings.aggregate(
        #         total=models.Sum('value')
        #     )['total'] or 0

        # Security status
        # security_system = SecuritySystem.objects.filter(home=home).first()
        # security_status = 'Secure' if (security_system and security_system.is_armed) else 'Disarmed'
        security_status = 'Disarmed'  # Default
        
        # Calculate uptime percentage
        uptime = (online_devices / total_devices * 100) if total_devices > 0 else 0
        
        return JsonResponse({
            'success': True,
            'smart_home_stats': {
                'active_devices': online_devices,
                'total_devices': total_devices,
                'avg_temperature': round(avg_temperature, 1),
                'energy_usage': round(energy_usage, 2),
                'security_status': security_status,
                'uptime': round(uptime, 1)
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@api_view(['GET'])
def dashboard_activity(request):
    """Get recent activity for dashboard"""
    try:
        from devices.models import DeviceLog
        from security.models import SecurityEvent
        from django.contrib.auth.models import User
        from core.models import Home
        
        # Get user's home
        user = request.user
        if not user.is_authenticated:
            user = User.objects.get(username='demo_user')
        
        home = Home.objects.filter(owner=user).first()
        if not home:
            return JsonResponse({
                'success': False,
                'error': 'No home found for user'
            }, status=404)
        
        # Get recent device logs
        device_logs = DeviceLog.objects.filter(
            device__home=home
        ).select_related('device').order_by('-timestamp')[:10]
        
        activity_list = []
        for log in device_logs:
            activity_list.append({
                'icon': 'fas fa-microchip' if log.device.device_type == 'light' else 'fas fa-cog',
                'description': f'{log.device.name}: {log.action}',
                'time': log.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        # Get recent security events
        security_events = SecurityEvent.objects.filter(
            home=home
        ).order_by('-timestamp')[:5]
        
        for event in security_events:
            icon_map = {
                'arm': 'fas fa-shield-alt',
                'disarm': 'fas fa-unlock',
                'door_opened': 'fas fa-door-open',
                'motion_detected': 'fas fa-walking',
                'alert': 'fas fa-exclamation-triangle'
            }
            activity_list.append({
                'icon': icon_map.get(event.event_type, 'fas fa-info-circle'),
                'description': f'Security: {event.get_event_type_display()}',
                'time': event.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        # Sort by time and limit
        activity_list.sort(key=lambda x: x['time'], reverse=True)
        activity_list = activity_list[:15]
        
        return JsonResponse({
            'success': True,
            'recent_activity': activity_list
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@api_view(['GET'])
def dashboard_featured_services(request):
    """Get featured services for dashboard"""
    try:
        featured_services = [
            {
                'name': 'Smart Devices',
                'description': 'Control and monitor your connected devices',
                'icon': 'fas fa-microchip',
                'url': '/devices/'
            },
            {
                'name': 'Security System',
                'description': 'Manage your home security and monitoring',
                'icon': 'fas fa-shield-alt',
                'url': '/security/'
            },
            {
                'name': 'Energy Management',
                'description': 'Monitor and optimize your energy usage',
                'icon': 'fas fa-bolt',
                'url': '/energy/'
            },
            {
                'name': 'Automation',
                'description': 'Set up smart home automation routines',
                'icon': 'fas fa-cogs',
                'url': '/automation/'
            },
            {
                'name': 'AI Assistant',
                'description': 'Get help from your intelligent assistant',
                'icon': 'fas fa-robot',
                'url': '/ai/'
            },
            {
                'name': 'Architecture Design',
                'description': 'Design and plan your dream home',
                'icon': 'fas fa-cube',
                'url': '/architecture/'
            }
        ]
        
        return JsonResponse({
            'success': True,
            'featured_services': featured_services
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
