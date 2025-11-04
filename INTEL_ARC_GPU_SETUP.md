# Intel Arc A750 GPU Setup for Stable Diffusion

## 🎯 **Goal: Make Stable Diffusion Use Your Intel Arc A750 GPU**

**Current Problem:** Stable Diffusion is running on CPU (3 minutes per image)  
**Target:** Use GPU (5-8 seconds per image) - **30-40x faster!**

---

## 📋 **Step-by-Step Setup Guide**

### **Step 1: Update `webui-user.bat`**

1. **Navigate to your Stable Diffusion WebUI folder**
   - Example: `C:\stable-diffusion-webui\`

2. **Find and open `webui-user.bat`** in Notepad

3. **Replace ALL contents with this:**

```bat
@echo off

set PYTHON=
set GIT=
set VENV_DIR=
set COMMANDLINE_ARGS=--api --listen --use-directml --precision full --no-half --opt-sdp-attention

cd /d "%~dp0"
call webui.bat
```

4. **Save and close**

---

### **Step 2: Install DirectML Support**

1. **Open PowerShell** (as Administrator)

2. **Navigate to your Stable Diffusion folder:**
   ```powershell
   cd "C:\path\to\stable-diffusion-webui"
   ```

3. **Activate the virtual environment:**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

4. **Install torch-directml:**
   ```powershell
   pip install torch-directml
   ```

5. **Verify installation:**
   ```powershell
   python -c "import torch_directml; print('DirectML installed successfully!')"
   ```

   **Expected output:**
   ```
   DirectML installed successfully!
   ```

---

### **Step 3: Update Intel Arc Drivers (Important!)**

1. **Check current driver version:**
   - Open **Intel Arc Control** (if installed)
   - Or go to Device Manager → Display adapters → Intel Arc A750

2. **Download latest drivers:**
   - Go to: https://www.intel.com/content/www/us/en/download/785597/
   - Download the latest Intel Arc Graphics driver
   - Install and **restart your PC**

---

### **Step 4: Restart Stable Diffusion**

1. **Close any running Stable Diffusion terminals**

2. **Double-click `webui-user.bat`** to start Stable Diffusion

3. **Watch the startup messages carefully!**

   **Look for these lines:**

   ✅ **GOOD (GPU working):**
   ```
   Using device: privateuseone
   ```
   or
   ```
   DirectML device: Intel(R) Arc(TM) A750 Graphics
   ```

   ❌ **BAD (CPU only):**
   ```
   Using device: cpu
   ```

4. **If you see "cpu"**, DirectML is not working - see troubleshooting below

---

### **Step 5: Test GPU Performance**

1. **Make sure Stable Diffusion is running** on http://127.0.0.1:7860

2. **In SafeNest project folder, run:**
   ```powershell
   .venv\Scripts\Activate.ps1
   python test_sd_api.py
   ```

3. **Check the results:**

   ✅ **GPU Working (5-10 seconds):**
   ```
   ✅ GPU IS WORKING! (Intel Arc A750 detected)
   🚀 Performance: EXCELLENT
   ⏱️ Generation time: 6.23 seconds for 512x512 with 20 steps
   ```

   ❌ **CPU Only (30+ seconds):**
   ```
   ❌ GPU IS NOT WORKING! Running on CPU!
   ⏱️ Generation time: 187.45 seconds for 512x512 with 20 steps
   ```

---

### **Step 6: Monitor GPU Usage**

1. **Open Task Manager** (Ctrl+Shift+Esc)

2. **Go to Performance tab**

3. **Find "GPU 0" or "GPU 1"** (should show Intel Arc A750)

4. **Generate an image in Stable Diffusion**

5. **Watch GPU usage:**
   - ✅ Should spike to **80-100%** during generation
   - ❌ If it stays at **0-5%**, GPU is not being used

---

## 🐛 **Troubleshooting**

### **Problem 1: "Using device: cpu" in Startup**

**Solution A: Reinstall torch-directml**
```powershell
cd "C:\path\to\stable-diffusion-webui"
.\venv\Scripts\Activate.ps1
pip uninstall torch-directml
pip install torch-directml
```

**Solution B: Check Python version**
```powershell
python --version
```
Should be Python 3.10.x (DirectML doesn't work well with 3.11+)

**Solution C: Try alternative DirectML fork**
- Download: https://github.com/lshqqytiger/stable-diffusion-webui-directml
- This is a fork specifically optimized for DirectML

---

### **Problem 2: "ModuleNotFoundError: No module named 'torch_directml'"**

**Solution:**
```powershell
cd "C:\path\to\stable-diffusion-webui"
.\venv\Scripts\Activate.ps1
pip install torch-directml
```

---

### **Problem 3: Still Slow (30+ seconds) Even with DirectML**

**Check 1: Verify GPU is being used**
- Open Task Manager → Performance → GPU
- Generate an image
- GPU usage should be 80-100%

**Check 2: Check Stable Diffusion startup messages**
- Look for "Using device: privateuseone" or "DirectML device"
- If you see "cpu", DirectML is not working

**Check 3: Try generating directly in SD UI**
- Open http://127.0.0.1:7860
- Generate an image there
- Check generation time
- Should be 5-10 seconds for 512x512, 20 steps

---

### **Problem 4: "RuntimeError: DirectML is not available"**

**Solution:**
1. Update Intel Arc drivers (see Step 3)
2. Restart PC
3. Reinstall torch-directml
4. Make sure you're using Python 3.10.x

---

## 📊 **Expected Performance**

### **With Intel Arc A750 GPU (DirectML working):**

| Settings | Expected Time |
|----------|---------------|
| 256x256, 10 steps | ~2 seconds |
| 512x512, 20 steps | **~5-8 seconds** ✅ |
| 768x768, 30 steps | ~15-20 seconds |
| 1024x1024, 50 steps | ~40-60 seconds |

### **With CPU Only (DirectML NOT working):**

| Settings | Expected Time |
|----------|---------------|
| 256x256, 10 steps | ~24 seconds |
| 512x512, 20 steps | **~3 minutes** ❌ |
| 768x768, 30 steps | ~10 minutes |
| 1024x1024, 50 steps | ~30 minutes |

---

## ✅ **Verification Checklist**

Before testing SafeNest integration, verify:

- [ ] `webui-user.bat` updated with DirectML flags
- [ ] `torch-directml` installed in SD's venv
- [ ] Intel Arc drivers updated to latest version
- [ ] PC restarted after driver update
- [ ] Stable Diffusion shows "Using device: privateuseone" on startup
- [ ] `test_sd_api.py` shows generation time < 10 seconds
- [ ] Task Manager shows GPU usage 80-100% during generation

---

## 🚀 **Once GPU is Working**

SafeNest is already configured for GPU performance:

**Current Settings:**
- Steps: 20 (good quality)
- Resolution: 512x512 (standard)
- Expected time: **5-8 seconds** with GPU

**To test:**
1. Go to: http://127.0.0.1:8000/architecture/image-generator/
2. Enter prompt: "modern house"
3. Click Generate
4. Should complete in **5-8 seconds**!

---

## 💡 **Alternative: Use IPEX (Intel Extension for PyTorch)**

If DirectML doesn't work, try IPEX instead:

**Update `webui-user.bat`:**
```bat
@echo off

set PYTHON=
set GIT=
set VENV_DIR=
set COMMANDLINE_ARGS=--api --listen --use-ipex --precision full

cd /d "%~dp0"
call webui.bat
```

**Install IPEX:**
```powershell
.\venv\Scripts\Activate.ps1
pip install intel-extension-for-pytorch
```

---

## 📞 **Need Help?**

If you're still having issues:

1. **Check Stable Diffusion startup messages** - copy the first 20 lines
2. **Run `test_sd_api.py`** - note the generation time
3. **Check Task Manager** - screenshot GPU usage during generation
4. **Share these details** so we can troubleshoot further

---

## 🎯 **Summary**

**Your Hardware:**
- CPU: Ryzen 7 5700X (good CPU, but slow for AI)
- GPU: Intel Arc A750 (excellent GPU for AI!)

**The Problem:**
- Stable Diffusion is using CPU instead of GPU
- 3 minutes per image instead of 5-8 seconds

**The Solution:**
- Enable DirectML in Stable Diffusion
- Install torch-directml
- Update Intel Arc drivers
- Verify GPU is being used

**Expected Result:**
- **30-40x faster generation** (5-8 seconds instead of 3 minutes)
- High quality 512x512 images
- Smooth SafeNest integration

---

**Last Updated:** November 4, 2025  
**Your Hardware:** Intel Arc A750 + Ryzen 7 5700X  
**Target Performance:** 5-8 seconds for 512x512, 20 steps

