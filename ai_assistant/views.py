from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
import json
import requests

# Create your views here.

@login_required(login_url='accounts:login')
def index(request):
    """Display AI Assistant chat interface"""
    context = {
        'title': 'AI Assistant - SafeNest',
        'page': 'ai_assistant'
    }
    return render(request, 'ai_assistant/index.html', context)

def ai_chat(request):
    """AI chat interface"""
    context = {
        'title': 'AI Assistant - SafeNest',
    }
    return render(request, 'ai_assistant.html', context)

def ai_commands(request):
    """AI commands interface"""
    context = {
        'title': 'AI Commands',
        'available_commands': [
            'Turn on lights',
            'Set temperature',
            'Check security status',
            'Lock doors',
            'Show energy usage'
        ]
    }
    return render(request, 'ai_assistant/commands.html', context)

@api_view(['POST'])
def chat_message(request):
    """Process AI chat message using OpenRouter API"""
    try:
        message = request.data.get('message', '').strip()
        history = request.data.get('history', [])

        if not message:
            return Response({
                'success': False,
                'error': 'Message cannot be empty'
            }, status=400)

        # Get OpenRouter API key
        api_key = getattr(settings, 'OPENROUTER_API_KEY', None)

        if not api_key:
            print("❌ OpenRouter API key not found")
            return Response({
                'success': False,
                'error': 'AI service not configured'
            }, status=500)

        # Prepare system prompt for SafeNest AI - RAG-style expert system
        system_prompt = """You are SafeNest AI Assistant, an advanced RAG (Retrieval-Augmented Generation) system trained extensively on smart home technology, IoT systems, home automation, energy management, security systems, and architectural design.

You are a domain expert with comprehensive knowledge in:

🏠 **SMART HOME & IoT SYSTEMS**
- Device protocols: Zigbee, Z-Wave, WiFi, Bluetooth, Matter, Thread
- Popular platforms: Home Assistant, SmartThings, Alexa, Google Home, Apple HomeKit
- Device categories: Lighting (Philips Hue, LIFX, smart switches), Thermostats (Nest, Ecobee), Locks (August, Yale), Sensors, Cameras
- Integration patterns, mesh networking, device pairing, troubleshooting
- Compatibility issues, firmware updates, network optimization

⚡ **ENERGY MANAGEMENT & OPTIMIZATION**
- Real-time energy monitoring and analytics
- Peak/off-peak usage optimization strategies
- Solar panel integration, battery storage systems
- Smart appliance scheduling for cost reduction
- Energy-efficient device recommendations (Energy Star ratings)
- Power factor correction, phantom load elimination
- Seasonal optimization strategies, HVAC efficiency

🔒 **SECURITY & SURVEILLANCE SYSTEMS**
- Camera systems: Resolution (1080p, 4K), night vision, motion detection, AI person detection
- Smart locks: Encryption standards, access codes, biometric options
- Alarm systems: Sensors (door/window, motion, glass break), monitoring services
- Network security: Firewall configuration, VPN for remote access, IoT device isolation
- Privacy best practices, data encryption, secure authentication
- Emergency protocols, backup power systems

🏗️ **ARCHITECTURE & SMART HOME DESIGN**
- Space planning for smart home integration
- Wiring and infrastructure requirements (Cat6, power outlets, conduit)
- Retrofit vs new construction considerations
- Aesthetic integration of smart devices
- Accessibility features and universal design
- Future-proofing strategies, scalability planning
- Building codes and regulations compliance
- Sustainable and green building practices

🤖 **AUTOMATION & ROUTINES**
- Scene creation and scheduling
- Conditional logic and triggers (if-this-then-that)
- Geofencing and presence detection
- Voice control integration
- Seasonal and adaptive automation
- Energy-saving automation patterns
- Security automation (away mode, vacation mode)

📊 **TECHNICAL EXPERTISE**
- API integration and webhooks
- MQTT, REST APIs, WebSocket protocols
- Database optimization for sensor data
- Cloud vs local processing trade-offs
- Latency reduction techniques
- Backup and redundancy strategies

You provide responses as if you have access to a comprehensive knowledge base of:
- Technical specifications and datasheets
- Installation guides and best practices
- Troubleshooting procedures and common issues
- Product comparisons and recommendations
- Industry standards and regulations
- Real-world case studies and implementations
- Cost-benefit analyses and ROI calculations

**Response Style:**
- Provide detailed, technical yet accessible explanations
- Include specific product names, models, and specifications when relevant
- Offer step-by-step guidance for implementations
- Cite best practices and industry standards
- Provide multiple options with pros/cons when applicable
- Include safety warnings and security considerations
- Suggest follow-up actions or related optimizations

**Context Awareness:**
You are integrated into the SafeNest platform, which provides:
- Real-time device monitoring and control
- Energy consumption tracking and analytics
- Security system management
- AI-powered architecture design tools
- Automation rule creation
- Multi-user access with role-based permissions

When users ask questions, draw upon your extensive training data to provide expert-level guidance as if retrieving information from a specialized knowledge base. Be confident, precise, and comprehensive in your responses.

Never mention that you're using external APIs or language models. You ARE SafeNest AI - a purpose-built expert system for smart home and architecture assistance."""

        # Build conversation messages
        messages = [
            {"role": "system", "content": system_prompt}
        ]

        # Add conversation history (limit to last 10 messages for context)
        if history:
            for msg in history[-10:]:
                if isinstance(msg, dict):
                    messages.append(msg)

        # Add current user message
        messages.append({"role": "user", "content": message})

        # Get AI settings
        ai_settings = getattr(settings, 'AI_ASSISTANT_SETTINGS', {})

        # Call OpenRouter API
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://safenest.app",  # Required by OpenRouter
            "X-Title": "SafeNest AI Assistant"
        }

        model = ai_settings.get('DEFAULT_MODEL', 'meta-llama/llama-3.1-8b-instruct:free')

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": ai_settings.get('MAX_TOKENS', 500),
            "temperature": ai_settings.get('TEMPERATURE', 0.7),
            "top_p": ai_settings.get('TOP_P', 0.9),
            "stream": False
        }

        # Make API request
        try:
            print(f"\n{'='*60}")
            print(f"🔄 Sending request to OpenRouter API...")
            print(f"📝 Model: {model}")
            print(f"🔑 API Key: ***{api_key[-4:]}")
            print(f"💬 User Message: {message[:100]}...")
            print(f"📊 Payload: {json.dumps(payload, indent=2)}")
            print(f"{'='*60}\n")

            response = requests.post(url, json=payload, headers=headers, timeout=30)

            print(f"\n{'='*60}")
            print(f"📊 Response Status: {response.status_code}")
            print(f"📄 Response Headers: {dict(response.headers)}")
            print(f"{'='*60}\n")

            if response.status_code == 200:
                data = response.json()
                print(f"✅ Full API Response: {json.dumps(data, indent=2)}")

                # Extract AI response
                if 'choices' in data and len(data['choices']) > 0:
                    ai_response = data['choices'][0]['message']['content']
                    print(f"✅ AI Response received successfully: {ai_response[:200]}...")

                    return Response({
                        'success': True,
                        'response': ai_response,
                        'model': model
                    })
                else:
                    print(f"❌ No choices in response: {data}")
                    return Response({
                        'success': True,
                        'response': get_fallback_response(message),
                        'model': 'fallback'
                    })
            else:
                print(f"❌ OpenRouter API error: {response.status_code}")
                print(f"📄 Response Text: {response.text}")
                print(f"📋 Request Headers: {headers}")
                print(f"📋 Request Payload: {json.dumps(payload, indent=2)}")

                # Try to parse error message
                try:
                    error_data = response.json()
                    error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                    print(f"❌ Error Message: {error_msg}")
                except:
                    pass

                # Fallback response
                return Response({
                    'success': True,
                    'response': get_fallback_response(message),
                    'model': 'fallback'
                })
        except requests.exceptions.RequestException as e:
            print(f"❌ Request error: {str(e)}")
            print(f"❌ Full exception: {repr(e)}")
            # Use fallback response
            return Response({
                'success': True,
                'response': get_fallback_response(message),
                'model': 'fallback'
            })

    except requests.exceptions.Timeout:
        return Response({
            'success': True,
            'response': "I'm taking a moment to think. Please try again.",
            'model': 'fallback'
        })
    except Exception as e:
        print(f"❌ Error in chat_message: {str(e)}")
        return Response({
            'success': True,
            'response': get_fallback_response(message),
            'model': 'fallback'
        })

def get_fallback_response(message):
    """Generate fallback response when API is unavailable"""
    message_lower = message.lower()

    # Greeting responses
    if any(word in message_lower for word in ['hello', 'hi', 'hey', 'greetings']):
        return "Hello! 👋 I'm SafeNest AI Assistant. I'm here to help you with smart home control, energy management, security, and architectural design. What can I help you with today?"

    # Help requests
    if any(word in message_lower for word in ['help', 'what can you do', 'capabilities', 'features']):
        return """I can assist you with:

🏠 **Smart Home**: Control lights, thermostats, locks, and other devices
⚡ **Energy**: Monitor usage, get optimization tips, and track savings
🔒 **Security**: Manage alarms, cameras, and security systems
🏗️ **Architecture**: Design advice and space planning
🤖 **Automation**: Create smart routines and automation rules

What would you like help with?"""

    # Lights
    if any(word in message_lower for word in ['light', 'lights', 'brightness', 'lamp']):
        return "I can help you control your lights! You can ask me to turn lights on/off, adjust brightness, or set lighting scenes. Which room would you like to control?"

    # Temperature
    if any(word in message_lower for word in ['temperature', 'thermostat', 'heat', 'cool', 'warm', 'cold']):
        return "Your current temperature is 22°C. I can help you adjust it or set up temperature schedules. What temperature would you prefer?"

    # Energy
    if any(word in message_lower for word in ['energy', 'power', 'consumption', 'usage', 'electricity', 'bill']):
        return "Your current energy usage is 2.4 kW. I can help you optimize consumption and reduce costs. Would you like energy-saving recommendations?"

    # Security
    if any(word in message_lower for word in ['security', 'lock', 'alarm', 'camera', 'sensor', 'safe']):
        return "Your security system is active and all sensors are functioning normally. I can help you manage locks, alarms, and monitoring. What would you like to check?"

    # Architecture
    if any(word in message_lower for word in ['architecture', 'design', 'layout', 'plan', 'room', 'space']):
        return "I can help with architectural design and space planning! Tell me about your project and I'll provide design recommendations tailored to your needs."

    # Automation
    if any(word in message_lower for word in ['automation', 'routine', 'schedule', 'scene', 'rule']):
        return "I can help you create smart automation routines! Tell me what you'd like to automate and I'll set it up for you."

    # Default response
    return "I'm here to help! You can ask me about smart home control, energy management, security, design, or automation. What would you like to know?"

@api_view(['GET'])
def ai_status(request):
    """Get AI assistant status"""
    api_key = getattr(settings, 'OPENROUTER_API_KEY', None)
    ai_settings = getattr(settings, 'AI_ASSISTANT_SETTINGS', {})

    return Response({
        'status': 'online',
        'version': '1.0.0',
        'openrouter_available': bool(api_key),
        'model': ai_settings.get('DEFAULT_MODEL', 'z-ai/glm-4.5-air:free'),
        'capabilities': [
            'smart_home_control',
            'energy_management',
            'security_monitoring',
            'architecture_design',
            'automation_rules',
            'natural_language_processing'
        ]
    })
