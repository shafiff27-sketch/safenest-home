# SafeNest Troubleshooting Guide

This guide helps you resolve common issues when running the SafeNest platform.

---

## 🔴 Common Error: "ModuleNotFoundError: No module named 'django'"

### **Error Message:**
```
Traceback (most recent call last):
  File "C:\Users\...\manage.py", line 11, in main
    from django.core.management import execute_from_command_line
ModuleNotFoundError: No module named 'django'

ImportError: Couldn't import Django. Are you sure it's installed and available 
on your PYTHONPATH environment variable? Did you forget to activate a virtual environment?
```

### **Cause:**
The virtual environment is not activated, so Python cannot find Django and other dependencies.

### **Solution:**

#### **Windows (PowerShell):**
```powershell
# Navigate to project directory
cd C:\Users\Shafi\OneDrive\Documents\Safenest2.0-main

# Activate virtual environment
.venv\Scripts\Activate.ps1

# If you get execution policy error, run this first:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate again
.venv\Scripts\Activate.ps1

# Run the server
python manage.py runserver
```

#### **Windows (Command Prompt):**
```cmd
cd C:\Users\Shafi\OneDrive\Documents\Safenest2.0-main
.venv\Scripts\activate.bat
python manage.py runserver
```

#### **Linux/Mac:**
```bash
cd /path/to/Safenest2.0-main
source .venv/bin/activate
python manage.py runserver
```

### **Verification:**
After activating, you should see `(.venv)` at the beginning of your command prompt:
```
(.venv) PS C:\Users\Shafi\OneDrive\Documents\Safenest2.0-main>
```

---

## 🔴 Error: "Execution Policy" (Windows PowerShell)

### **Error Message:**
```
.venv\Scripts\Activate.ps1 : File cannot be loaded because running scripts 
is disabled on this system.
```

### **Solution:**
```powershell
# Run PowerShell as Administrator (optional) or run this command:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then activate the virtual environment
.venv\Scripts\Activate.ps1
```

---

## 🔴 Error: "Port already in use"

### **Error Message:**
```
Error: That port is already in use.
```

### **Solution:**

#### **Option 1: Kill the process using the port**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F
```

#### **Option 2: Use a different port**
```bash
python manage.py runserver 8001
```

---

## 🔴 Error: "No module named 'rest_framework'" or other packages

### **Error Message:**
```
ModuleNotFoundError: No module named 'rest_framework'
ModuleNotFoundError: No module named 'channels'
ModuleNotFoundError: No module named 'redis'
```

### **Solution:**
```bash
# Make sure virtual environment is activated
.venv\Scripts\Activate.ps1

# Install all dependencies
pip install -r requirements.txt

# If requirements.txt is missing, install manually:
pip install django==5.1.1
pip install djangorestframework==3.15.2
pip install channels==4.0.0
pip install daphne==4.0.0
pip install django-redis==6.0.0
pip install redis==5.0.1
pip install python-decouple==3.8
```

---

## 🔴 Error: "django_redis module not found"

### **Solution:**
```bash
pip install django-redis redis
```

---

## 🔴 Error: "OPENROUTER_API_KEY not found"

### **Error Message:**
```
❌ OpenRouter API Key not found in environment
```

### **Solution:**

1. **Check `.env` file exists** in the project root
2. **Add your API key** to `.env`:
   ```env
   OPENROUTER_API_KEY=sk-or-v1-your-api-key-here
   OPENROUTER_MODEL=minimax/minimax-m2:free
   ```
3. **Restart the server** to load the new environment variables

---

## 🔴 Database Errors

### **Error: "no such table"**
```
django.db.utils.OperationalError: no such table: accounts_customuser
```

### **Solution:**
```bash
# Run migrations
python manage.py makemigrations
python manage.py migrate

# If that doesn't work, reset the database:
# WARNING: This will delete all data!
del db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

---

## 🔴 Static Files Not Loading

### **Error:**
CSS/JS files not loading, 404 errors in browser console

### **Solution:**
```bash
# Collect static files
python manage.py collectstatic --noinput

# For development, make sure DEBUG=True in settings.py
```

---

## 🔴 Redis Connection Error

### **Error Message:**
```
redis.exceptions.ConnectionError: Error connecting to Redis
```

### **Solution:**

#### **Windows:**
```powershell
# Install Redis using Chocolatey
choco install redis-64

# Or download from: https://github.com/microsoftarchive/redis/releases

# Start Redis
redis-server
```

#### **Linux:**
```bash
sudo apt-get install redis-server
sudo systemctl start redis
```

#### **Mac:**
```bash
brew install redis
brew services start redis
```

#### **Alternative: Disable Redis (for testing)**
In `safenest/settings.py`, comment out Redis cache:
```python
# CACHES = {
#     'default': {
#         'BACKEND': 'django_redis.cache.RedisCache',
#         'LOCATION': 'redis://127.0.0.1:6379/1',
#     }
# }

# Use dummy cache instead
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
    }
}
```

---

## 🔴 AI Assistant Not Responding

### **Possible Causes:**
1. Missing OpenRouter API key
2. Invalid API key
3. Network connectivity issues
4. API rate limits exceeded

### **Solution:**

1. **Check API key in `.env`:**
   ```env
   OPENROUTER_API_KEY=sk-or-v1-your-actual-key-here
   ```

2. **Verify API key is valid:**
   - Visit https://openrouter.ai/keys
   - Check if key is active and has credits

3. **Check server logs** for detailed error messages

4. **Test with a different model:**
   ```env
   OPENROUTER_MODEL=meta-llama/llama-3.1-8b-instruct:free
   ```

---

## 🔴 Login Issues / Slow Performance

### **Solution:**
```bash
# Clear cache
python manage.py shell
>>> from django.core.cache import cache
>>> cache.clear()
>>> exit()

# Restart server
python manage.py runserver
```

---

## 📋 Complete Startup Checklist

Follow these steps every time you start working on SafeNest:

### **1. Navigate to Project Directory**
```bash
cd C:\Users\Shafi\OneDrive\Documents\Safenest2.0-main
```

### **2. Activate Virtual Environment**
```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows CMD
.venv\Scripts\activate.bat

# Linux/Mac
source .venv/bin/activate
```

### **3. Verify Environment**
```bash
# You should see (.venv) in your prompt
# Check Python version
python --version

# Check Django is installed
python -m django --version
```

### **4. Check Environment Variables**
```bash
# Verify .env file exists and contains:
# - OPENROUTER_API_KEY
# - OPENROUTER_MODEL
```

### **5. Run Migrations (if needed)**
```bash
python manage.py migrate
```

### **6. Start the Server**
```bash
python manage.py runserver
```

### **7. Access the Application**
```
http://127.0.0.1:8000/
```

---

## 🛠️ Quick Fixes

### **Reset Everything (Nuclear Option)**
```bash
# WARNING: This deletes all data!

# 1. Deactivate virtual environment
deactivate

# 2. Delete virtual environment
rmdir /s .venv

# 3. Delete database
del db.sqlite3

# 4. Recreate virtual environment
python -m venv .venv

# 5. Activate it
.venv\Scripts\Activate.ps1

# 6. Install dependencies
pip install -r requirements.txt

# 7. Run migrations
python manage.py migrate

# 8. Create superuser
python manage.py createsuperuser

# 9. Collect static files
python manage.py collectstatic --noinput

# 10. Start server
python manage.py runserver
```

---

## 📞 Getting Help

If you're still experiencing issues:

1. **Check the logs** - Look at the terminal output for error messages
2. **Check browser console** - Press F12 in your browser and look for errors
3. **Verify all dependencies** - Run `pip list` to see installed packages
4. **Check Django version** - Run `python -m django --version`
5. **Review settings** - Make sure `safenest/settings.py` is configured correctly

---

## 🎯 Common Commands Reference

```bash
# Activate virtual environment
.venv\Scripts\Activate.ps1

# Run server
python manage.py runserver

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Clear cache
python manage.py shell
>>> from django.core.cache import cache
>>> cache.clear()

# Check installed packages
pip list

# Install dependencies
pip install -r requirements.txt

# Update a package
pip install --upgrade package-name
```

---

## ✅ Success Indicators

When everything is working correctly, you should see:

```
✅ OpenRouter API Key loaded: ***62ea
Watching for file changes with StatReloader
Performing system checks...
System check identified no issues (0 silenced).
November 04, 2025 - XX:XX:XX
Django version 5.1.1, using settings 'safenest.settings'
Starting ASGI/Daphne version 4.0.0 development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

Then you can access:
- **Dashboard**: http://127.0.0.1:8000/dashboard/
- **AI Assistant**: http://127.0.0.1:8000/ai/
- **Architecture**: http://127.0.0.1:8000/architecture/
- **Image Generator**: http://127.0.0.1:8000/architecture/image-generator/

---

**Last Updated:** November 4, 2025  
**SafeNest Version:** 2.0

