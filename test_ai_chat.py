#!/usr/bin/env python
"""
Test script for SafeNest AI Chat functionality
Tests the OpenRouter API integration and chat endpoint
"""

import os
import sys
import django
import json
import requests
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'safenest.settings')
sys.path.insert(0, str(Path(__file__).parent))
django.setup()

from django.conf import settings
from django.test import Client
from django.contrib.auth.models import User

def test_openrouter_api():
    """Test OpenRouter API directly"""
    print("\n" + "="*60)
    print("🧪 TEST 1: OpenRouter API Direct Connection")
    print("="*60)
    
    api_key = getattr(settings, 'OPENROUTER_API_KEY', None)
    
    if not api_key:
        print("❌ FAILED: OpenRouter API key not found")
        return False
    
    print(f"✅ API Key found: ***{api_key[-4:]}")
    
    # Test API call
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8001",
        "X-Title": "SafeNest AI Assistant"
    }
    
    payload = {
        "model": "z-ai/glm-4.5-air:free",
        "messages": [
            {"role": "user", "content": "Hello, please respond with 'API test successful'"}
        ],
        "max_tokens": 50,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            ai_response = data['choices'][0]['message']['content']
            print(f"✅ API Response: {ai_response}")
            return True
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Connection Error: {str(e)}")
        return False

def test_ai_chat_endpoint():
    """Test the AI chat endpoint"""
    print("\n" + "="*60)
    print("🧪 TEST 2: AI Chat Endpoint")
    print("="*60)
    
    client = Client()
    
    # Create test user
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        user = User.objects.create_user(username='testuser', password='testpass123')
    
    # Login
    client.login(username='testuser', password='testpass123')
    
    # Test chat endpoint
    chat_data = {
        'message': 'Hello, what can you help me with?',
        'history': []
    }
    
    try:
        response = client.post(
            '/ai/api/chat/',
            data=json.dumps(chat_data),
            content_type='application/json'
        )
        
        if response.status_code == 200:
            data = json.loads(response.content)
            if data.get('success'):
                print(f"✅ Chat Response: {data.get('response')[:100]}...")
                print(f"✅ Model: {data.get('model')}")
                return True
            else:
                print(f"❌ API Error: {data.get('error')}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            print(f"Response: {response.content}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_ai_status_endpoint():
    """Test the AI status endpoint"""
    print("\n" + "="*60)
    print("🧪 TEST 3: AI Status Endpoint")
    print("="*60)
    
    client = Client()
    
    try:
        response = client.get('/ai/api/status/')
        
        if response.status_code == 200:
            data = json.loads(response.content)
            print(f"✅ Status: {data.get('status')}")
            print(f"✅ OpenRouter Available: {data.get('openrouter_available')}")
            print(f"✅ Model: {data.get('model')}")
            print(f"✅ Capabilities: {', '.join(data.get('capabilities', []))}")
            return True
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("\n" + "🤖 SafeNest AI Chat Test Suite".center(60))
    print("="*60)
    
    results = {
        'OpenRouter API': test_openrouter_api(),
        'AI Status Endpoint': test_ai_status_endpoint(),
        'AI Chat Endpoint': test_ai_chat_endpoint(),
    }
    
    print("\n" + "="*60)
    print("📊 TEST RESULTS SUMMARY")
    print("="*60)
    
    for test_name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    all_passed = all(results.values())
    
    print("\n" + "="*60)
    if all_passed:
        print("🎉 ALL TESTS PASSED! AI Chat is fully functional.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    print("="*60 + "\n")
    
    return all_passed

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

