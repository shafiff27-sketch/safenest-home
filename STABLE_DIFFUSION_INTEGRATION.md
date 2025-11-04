# Stable Diffusion Integration Guide

This guide explains how the SafeNest AI Image Generator integrates with your local Stable Diffusion installation.

---

## 🎨 **Overview**

SafeNest now has a fully functional AI Image Generator that uses your local Stable Diffusion installation to generate architectural images from text prompts.

### **How It Works:**

1. **User enters prompt** in SafeNest (http://127.0.0.1:8000/architecture/image-generator/)
2. **SafeNest sends request** to Stable Diffusion API (http://127.0.0.1:7860)
3. **Stable Diffusion generates image** using v1-5-pruned-emaonly.safetensors model
4. **Image is returned** to SafeNest and saved to media folder
5. **User can view and download** the generated image

---

## ✅ **Prerequisites**

### **1. Stable Diffusion WebUI**
- ✅ Installed from: https://github.com/AUTOMATIC1111/stable-diffusion-webui
- ✅ Model: v1-5-pruned-emaonly.safetensors (from Hugging Face)
- ✅ Running on: http://localhost:7860
- ✅ API enabled with `--api` flag

### **2. SafeNest Django Server**
- ✅ Running on: http://127.0.0.1:8000
- ✅ Virtual environment activated
- ✅ Required packages installed: `requests`, `pillow`

---

## 🚀 **Starting Both Services**

### **Step 1: Start Stable Diffusion**

Navigate to your Stable Diffusion WebUI folder and run:

```bash
# Windows
.\webui-user.bat

# Linux/Mac
./webui.sh
```

**Your `webui-user.bat` should contain:**
```bat
@echo off

set PYTHON=
set GIT=
set VENV_DIR=
set COMMANDLINE_ARGS=--skip-torch-cuda-test --use-ipex --no-half --precision full --api --listen

cd /d "%~dp0"
call webui.bat
```

**Important:** The `--api` flag is required!

**Verify it's running:**
- Open browser: http://127.0.0.1:7860
- Check API docs: http://127.0.0.1:7860/docs

### **Step 2: Start SafeNest Django Server**

```bash
# Navigate to SafeNest project
cd C:\Users\Shafi\OneDrive\Documents\Safenest2.0-main

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Run server
python manage.py runserver
```

**Verify it's running:**
- Open browser: http://127.0.0.1:8000

---

## 🎯 **Using the AI Image Generator**

### **Access the Generator:**
```
http://127.0.0.1:8000/architecture/image-generator/
```

Or navigate: **Architecture** → **AI Image Generator** button (top right)

### **Generate an Image:**

1. **Enter a prompt** (max 75 characters):
   - Example: "Modern glass house with minimalist design and mountain view"
   - Example: "Victorian mansion with ornate details and garden"
   - Example: "Futuristic skyscraper with curved glass facade"

2. **Click "Generate Image"** or press Enter

3. **Wait for generation** (typically 10-30 seconds depending on your hardware)

4. **View the result** - Image will appear automatically

5. **Download** - Click "Download Image" button for one-click download

### **Additional Actions:**

- **Generate Again** - Regenerate with the same prompt
- **New Prompt** - Clear and start fresh

---

## 🔧 **Technical Details**

### **Backend Integration** (`architecture/views.py`)

The `generate_image_ai` function:

1. **Receives prompt** from frontend
2. **Enhances prompt** for better quality:
   ```python
   enhanced_prompt = f"{prompt}, high quality, detailed, professional architecture photography, 8k"
   ```
3. **Calls Stable Diffusion API** at `http://127.0.0.1:7860/sdapi/v1/txt2img`
4. **Generation settings:**
   - Steps: 30 (higher = better quality)
   - Width: 768px
   - Height: 512px
   - CFG Scale: 7 (how closely to follow prompt)
   - Sampler: Euler a
   - Negative prompt: "blurry, low quality, distorted, ugly, bad anatomy, watermark, text"

5. **Saves image** to `media/generated_images/`
6. **Returns image URL** to frontend

### **Frontend Integration** (`templates/architecture/image_generator.html`)

The JavaScript:

1. **Captures user input** with character counter
2. **Sends POST request** to `/architecture/api/generate-image/`
3. **Shows loading animation** during generation
4. **Displays generated image** when ready
5. **Enables download** with one click

### **File Storage**

Generated images are saved to:
```
SafeNest2.0-main/
└── media/
    └── generated_images/
        └── architecture_20251104_062700_a1b2c3d4.png
```

Filename format: `architecture_{timestamp}_{uuid}.png`

---

## 📊 **Generation Settings Explained**

### **Steps (30)**
- Number of denoising steps
- Higher = better quality but slower
- Range: 20-50 recommended
- 30 is a good balance

### **CFG Scale (7)**
- Classifier Free Guidance scale
- How closely to follow the prompt
- Range: 7-12 recommended
- 7 = balanced, 12 = very strict

### **Sampler (Euler a)**
- Algorithm used for generation
- Euler a is fast and produces good results
- Other options: DPM++ 2M, DDIM, etc.

### **Resolution (768x512)**
- Width x Height in pixels
- 768x512 is good for architectural images
- Higher resolution = more VRAM needed

### **Negative Prompt**
- What to avoid in the image
- Helps improve quality
- Default: "blurry, low quality, distorted, ugly, bad anatomy, watermark, text"

---

## 🎨 **Customization**

### **Change Generation Settings**

Edit `architecture/views.py`, line ~405:

```python
payload = {
    "prompt": enhanced_prompt,
    "negative_prompt": "blurry, low quality, distorted, ugly, bad anatomy, watermark, text",
    "steps": 30,        # Change this (20-50)
    "width": 768,       # Change this (512, 768, 1024)
    "height": 512,      # Change this (512, 768, 1024)
    "cfg_scale": 7,     # Change this (7-12)
    "sampler_name": "Euler a",  # Change this (see SD docs)
    "seed": -1,         # -1 for random, or specific number
}
```

### **Change Prompt Enhancement**

Edit `architecture/views.py`, line ~401:

```python
# Current
enhanced_prompt = f"{prompt}, high quality, detailed, professional architecture photography, 8k"

# Custom example
enhanced_prompt = f"{prompt}, photorealistic, 4k, architectural digest, award winning"
```

### **Change Image Size Limit**

Edit `templates/architecture/image_generator.html`, line ~356:

```html
<!-- Current: 75 characters -->
<textarea maxlength="75" ...></textarea>

<!-- Change to 150 characters -->
<textarea maxlength="150" ...></textarea>
```

Also update `architecture/views.py`, line ~387:

```python
if len(prompt) > 150:  # Change from 75 to 150
    return Response({'error': 'Prompt must be 150 characters or less'}, status=400)
```

---

## 🐛 **Troubleshooting**

### **Error: "Cannot connect to Stable Diffusion"**

**Cause:** Stable Diffusion is not running or API is not enabled

**Solution:**
1. Make sure Stable Diffusion is running on http://127.0.0.1:7860
2. Check that `--api` flag is in your `webui-user.bat`
3. Restart Stable Diffusion
4. Verify API docs are accessible: http://127.0.0.1:7860/docs

### **Error: "Image generation timed out"**

**Cause:** Generation took longer than 5 minutes

**Solution:**
1. Use a simpler prompt
2. Reduce the number of steps (e.g., from 30 to 20)
3. Reduce image resolution
4. Check your GPU/CPU usage

### **Error: "No images generated"**

**Cause:** Stable Diffusion returned empty response

**Solution:**
1. Check Stable Diffusion console for errors
2. Make sure the model is loaded correctly
3. Try generating an image directly in Stable Diffusion UI first
4. Check if you have enough VRAM/RAM

### **Images are low quality**

**Solution:**
1. Increase steps (e.g., from 30 to 40)
2. Increase CFG scale (e.g., from 7 to 9)
3. Use a better model (e.g., SD 1.5 → SD 2.1 → SDXL)
4. Improve your prompt (be more specific)
5. Add quality keywords: "high quality, detailed, 8k, professional"

### **Generation is too slow**

**Solution:**
1. Reduce steps (e.g., from 30 to 20)
2. Reduce resolution (e.g., from 768x512 to 512x512)
3. Use a faster sampler (e.g., Euler a → DPM++ 2M Karras)
4. Close other applications to free up resources

---

## 📝 **Example Prompts**

### **Modern Architecture:**
- "Modern glass house with minimalist design"
- "Contemporary villa with infinity pool"
- "Sleek office building with steel and glass"

### **Traditional Architecture:**
- "Victorian mansion with ornate details"
- "Colonial house with white columns"
- "Tudor style home with timber framing"

### **Futuristic Architecture:**
- "Futuristic skyscraper with curved facade"
- "Sci-fi space station interior"
- "Cyberpunk city building with neon lights"

### **Natural Integration:**
- "Eco-friendly house built into hillside"
- "Treehouse with modern amenities"
- "Beach house with ocean view"

---

## 🔒 **Security Notes**

- Stable Diffusion runs **locally** - no data sent to external servers
- Generated images are saved **locally** in your media folder
- No API keys required for Stable Diffusion (it's your local installation)
- Images are accessible at `/media/generated_images/` URL

---

## 📈 **Performance Tips**

1. **Use GPU acceleration** - Make sure Stable Diffusion is using your GPU
2. **Close unnecessary apps** - Free up VRAM/RAM
3. **Use appropriate resolution** - Don't go higher than needed
4. **Batch generate** - If you need multiple images, generate them in sequence
5. **Monitor resources** - Use Task Manager to check GPU/CPU usage

---

## 🎯 **Next Steps**

### **Potential Enhancements:**

1. **Multiple image generation** - Generate 2-4 variations at once
2. **Image-to-image** - Upload a sketch and refine it
3. **Inpainting** - Edit specific parts of generated images
4. **Style presets** - Quick buttons for "Modern", "Traditional", etc.
5. **History** - Save and browse previously generated images
6. **Favorites** - Mark and organize favorite generations
7. **Share** - Share generated images with other users

---

## 📞 **Support**

If you encounter issues:

1. **Check both servers are running:**
   - Stable Diffusion: http://127.0.0.1:7860
   - SafeNest: http://127.0.0.1:8000

2. **Check browser console** (F12) for JavaScript errors

3. **Check Django terminal** for backend errors

4. **Check Stable Diffusion terminal** for generation errors

5. **Verify API is enabled:**
   - Visit http://127.0.0.1:7860/docs
   - Should see Swagger API documentation

---

**Last Updated:** November 4, 2025  
**SafeNest Version:** 2.0  
**Stable Diffusion:** v1.5 (pruned-emaonly)

