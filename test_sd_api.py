"""
Test script to verify Stable Diffusion API is working
Run this to test if SD can generate images before using the web interface
"""

import requests
import json
import time

print("=" * 60)
print("🧪 Testing Stable Diffusion API Connection...")
print("=" * 60)

# Test 1: Check if API is accessible
print("\n1️⃣ Testing API accessibility...")
try:
    response = requests.get("http://127.0.0.1:7860/sdapi/v1/sd-models", timeout=5)
    if response.status_code == 200:
        print("✅ API is accessible!")
        models = response.json()
        if models:
            print(f"✅ Model loaded: {models[0]['title']}")
        else:
            print("⚠️ No models loaded!")
    else:
        print(f"❌ API returned status {response.status_code}")
        exit(1)
except Exception as e:
    print(f"❌ Cannot connect to Stable Diffusion API: {e}")
    print("\n💡 Make sure:")
    print("   1. Stable Diffusion is running on http://127.0.0.1:7860")
    print("   2. It was started with --api flag")
    exit(1)

# Test 2: Try to generate a simple image
print("\n2️⃣ Testing image generation (GPU TEST)...")
print("⏳ With Intel Arc A750 GPU: should take 2-5 seconds")
print("⏳ With CPU only: will take 10-60 seconds")
print("💡 Watch your Stable Diffusion terminal for progress!\n")

payload = {
    "prompt": "house",
    "negative_prompt": "",
    "steps": 20,  # Normal steps to test GPU
    "width": 512,  # Normal size
    "height": 512,  # Normal size
    "cfg_scale": 7,
    "sampler_name": "Euler a",
    "seed": -1,
}

print(f"📊 Settings: {payload['steps']} steps, {payload['width']}x{payload['height']}")
print(f"🔄 Sending request...\n")

start_time = time.time()

try:
    response = requests.post(
        "http://127.0.0.1:7860/sdapi/v1/txt2img",
        json=payload,
        timeout=300  # 5 minutes
    )
    
    elapsed = time.time() - start_time
    
    if response.status_code == 200:
        result = response.json()
        if 'images' in result and len(result['images']) > 0:
            print(f"✅ Image generated successfully!")
            print(f"⏱️ Generation time: {elapsed:.2f} seconds")
            print(f"📊 Image size: {len(result['images'][0])} bytes (base64)")
            
            # Save the image
            import base64
            image_data = base64.b64decode(result['images'][0])
            with open('test_output.png', 'wb') as f:
                f.write(image_data)
            print(f"💾 Saved to: test_output.png")
            
            print("\n" + "=" * 60)
            print("🎉 SUCCESS! Stable Diffusion is working!")
            print("=" * 60)
            print(f"\n⏱️ Generation time: {elapsed:.2f} seconds for 512x512 with 20 steps")

            if elapsed < 10:
                print("✅ GPU IS WORKING! (Intel Arc A750 detected)")
                print("🚀 Performance: EXCELLENT")
                print("💡 You can now use high quality settings!")
            elif elapsed < 30:
                print("⚠️ GPU might be working, but slower than expected")
                print("💡 Check Task Manager to see if GPU is being used")
            else:
                print("❌ GPU IS NOT WORKING! Running on CPU!")
                print("💡 DirectML is not configured correctly")
                print("💡 Check Stable Diffusion startup messages for 'Using device: cpu'")
            
        else:
            print(f"❌ No images in response")
            print(f"Response: {result}")
    else:
        print(f"❌ API returned status {response.status_code}")
        print(f"Response: {response.text}")
        
except requests.exceptions.Timeout:
    elapsed = time.time() - start_time
    print(f"❌ TIMEOUT after {elapsed:.0f} seconds!")
    print("\n💡 Possible issues:")
    print("   1. Your CPU is too slow for Stable Diffusion")
    print("   2. Stable Diffusion is stuck (check SD terminal)")
    print("   3. Not enough RAM/VRAM")
    print("\n💡 Solutions:")
    print("   1. Try generating directly in Stable Diffusion UI first")
    print("   2. Close other applications to free up resources")
    print("   3. Consider using a GPU instead of CPU")
    print("   4. Use an online service instead of local SD")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)

