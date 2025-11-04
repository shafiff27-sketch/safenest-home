# Stable Diffusion Performance Notes

## 🔍 **Hardware Performance Test Results**

**Date:** November 4, 2025  
**Test:** Generated 256x256 image with 5 steps

### **Results:**
- ✅ Stable Diffusion API is working correctly
- ⏱️ Generation time: **12.17 seconds** for 256x256 with 5 steps
- 🐌 **Your CPU is VERY SLOW for Stable Diffusion**

### **Estimated Generation Times:**

| Settings | Expected Time |
|----------|---------------|
| 256x256, 5 steps | ~12 seconds |
| 256x256, 10 steps | ~24 seconds |
| 512x512, 10 steps | ~96 seconds (1.6 min) |
| 512x512, 20 steps | ~192 seconds (3.2 min) |

---

## ⚙️ **Current SafeNest Settings (Optimized for Your CPU)**

To avoid timeouts, the system is now configured with:

```python
Steps: 10              # Minimal for speed
Width: 256px           # Small size
Height: 256px          # Small size
CFG Scale: 7           # Balanced
Sampler: Euler a       # Fast
Timeout: 300 seconds   # 5 minutes (plenty of time)
```

**Expected generation time:** ~20-30 seconds

---

## 🎯 **Why This Matters**

Your original request was for:
- ✅ 20 steps
- ✅ 512x512 resolution

But with your CPU, this would take **~3 minutes per image**, which was causing timeouts.

**Current compromise:**
- ✅ 10 steps (faster)
- ✅ 256x256 (smaller but faster)
- ✅ ~20-30 seconds (acceptable)

---

## 🚀 **How to Get Better Performance**

### **Option 1: Use GPU (Recommended)**

If you have a dedicated GPU (NVIDIA, AMD), configure Stable Diffusion to use it:

1. Check if you have a GPU: `nvidia-smi` (for NVIDIA)
2. Reinstall Stable Diffusion with GPU support
3. Generation will be **10-50x faster**

### **Option 2: Reduce Settings Further**

Edit `architecture/views.py` line ~404:

```python
payload = {
    "steps": 5,        # Even faster (was 10)
    "width": 128,      # Tiny (was 256)
    "height": 128,     # Tiny (was 256)
}
```

**Expected time:** ~6 seconds (but very low quality)

### **Option 3: Increase Settings (If You Don't Mind Waiting)**

Edit `architecture/views.py` line ~404:

```python
payload = {
    "steps": 20,       # Better quality (was 10)
    "width": 512,      # Larger (was 256)
    "height": 512,     # Larger (was 256)
}
```

**Expected time:** ~3 minutes (but better quality)

### **Option 4: Use Online Service**

Instead of local Stable Diffusion, use an online API:
- Stability AI API (paid)
- Replicate (pay-per-use)
- Hugging Face Inference API (free tier available)

These are **much faster** because they use powerful GPUs.

---

## 📊 **Current Status**

✅ **Stable Diffusion is working**  
✅ **Integration is complete**  
✅ **Settings optimized for your CPU**  
⚠️ **Images will be small (256x256) but fast (~20-30 sec)**  

---

## 🧪 **Test File**

A test script `test_sd_api.py` has been created. Run it anytime to test SD:

```bash
python test_sd_api.py
```

This will:
1. Check if SD API is accessible
2. Generate a test image
3. Show generation time
4. Save to `test_output.png`

---

## 💡 **Recommendations**

### **For Quick Testing:**
- Current settings (256x256, 10 steps) are fine
- ~20-30 seconds per image
- Good enough to test the feature

### **For Production Use:**
- Get a GPU (NVIDIA GTX 1060 or better)
- Or use an online API service
- Or accept 3-minute wait times for 512x512 images

### **For Your Specific Hardware:**
- Your CPU can handle Stable Diffusion, but it's slow
- 256x256 images are acceptable for previews
- Consider this a "proof of concept" until you get a GPU

---

## 🎨 **What to Expect**

When you generate an image now:

1. **Enter prompt** (max 75 characters)
2. **Click Generate**
3. **Wait ~20-30 seconds** (watch Django terminal for progress)
4. **See small 256x256 image** (not high quality, but fast)
5. **Download if you like it**

The images won't be amazing quality, but the **feature works** and you can upgrade the settings when you have better hardware.

---

## 🔧 **Technical Details**

### **Why CPU is Slow:**

Stable Diffusion requires:
- Millions of matrix multiplications
- Floating point operations
- Large model (4GB+) loaded in RAM

GPUs are designed for this, CPUs are not.

### **Your CPU Performance:**

Based on the test:
- **12 seconds** for 256x256, 5 steps
- This suggests an older or low-power CPU
- Possibly running on integrated graphics
- No dedicated GPU acceleration

### **Comparison:**

| Hardware | 512x512, 20 steps |
|----------|-------------------|
| Your CPU | ~3 minutes |
| RTX 3060 | ~3 seconds |
| RTX 4090 | ~1 second |

**Your CPU is ~60x slower than a mid-range GPU!**

---

## ✅ **Bottom Line**

The integration is **complete and working**. The only limitation is your hardware speed.

**Current settings (256x256, 10 steps) will work reliably in ~20-30 seconds.**

If you want better quality/larger images, you'll need:
1. A GPU, or
2. An online API service, or
3. Patience to wait 3+ minutes per image

---

**Last Updated:** November 4, 2025  
**Test Image:** test_output.png (generated successfully)

