# SafeNest 2.0 - Setup Guide

This guide will walk you through setting up and running the SafeNest project on a new machine after cloning from GitHub.

## 📋 Prerequisites

Before you begin, ensure you have the following installed on your machine:

- **Python 3.8 or higher** (check with `python --version` or `python3 --version`)
- **Git** (to clone the repository)
- **pip** (Python package manager, usually comes with Python)
- **Redis** (optional, for real-time features and task queuing)
  - **Windows**: Download from [Redis for Windows](https://github.com/microsoftarchive/redis/releases) or use WSL
  - **macOS**: `brew install redis`
  - **Linux**: `sudo apt-get install redis-server` (Ubuntu/Debian)

---

## 🚀 Step-by-Step Setup

### Step 1: Clone the Repository

Open your terminal/command prompt and navigate to the directory where you want to store the project:

```bash
git clone <your-repository-url>
cd Safenest2.0-main
```

Replace `<your-repository-url>` with your actual GitHub repository URL.

---

### Step 2: Create a Virtual Environment

Create a virtual environment to isolate project dependencies:

**Windows:**
```bash
python -m venv venv
```

**macOS/Linux:**
```bash
python3 -m venv venv
```

---

### Step 3: Activate the Virtual Environment

Activate the virtual environment before installing dependencies:

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` at the beginning of your command prompt, indicating the virtual environment is active.

---

### Step 4: Install Dependencies

Install all required Python packages from `requirements.txt`:

```bash
pip install -r requirements.txt
```

This will install:
- Django 5.1.1
- Django REST Framework
- Channels (for WebSockets)
- Celery (for background tasks)
- Pillow (for image processing)
- And other dependencies

**Note:** If you encounter permission errors, try:
- Windows: Run PowerShell/Command Prompt as Administrator
- macOS/Linux: Use `sudo pip install -r requirements.txt` (not recommended, better to fix permissions)

---

### Step 5: Set Up Environment Variables

The project uses `python-decouple` to manage environment variables. Create a `.env` file in the project root directory:

**Create `.env` file:**

**Windows (PowerShell):**
```powershell
New-Item -Path .env -ItemType File
```

**Windows (Command Prompt):**
```cmd
type nul > .env
```

**macOS/Linux:**
```bash
touch .env
```

**Add the following content to `.env`:**

```env
# Django Settings
SECRET_KEY=your-secret-key-here-change-this-to-a-random-string
DEBUG=True

# OpenRouter AI API (Optional - for AI Assistant features)
OPENROUTER_API_KEY=your-openrouter-api-key-here
```

**Important:**
- Generate a secure `SECRET_KEY` - you can use [Django Secret Key Generator](https://djecrety.ir/) or run:
  ```bash
  python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
  ```
- Replace `your-secret-key-here-change-this-to-a-random-string` with the generated key
- For `OPENROUTER_API_KEY`: Only required if you plan to use AI Assistant features. Get your API key from [OpenRouter](https://openrouter.ai/keys)
- Set `DEBUG=False` for production environments

**Example `.env` file:**
```env
SECRET_KEY=django-insecure-abc123xyz789change-this-in-production
DEBUG=True
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxx
```

---

### Step 6: Set Up the Database

Run Django migrations to create the database tables:

```bash
python manage.py migrate
```

This will create a `db.sqlite3` file in your project root with all necessary database tables.

**Note:** If you want to use a different database (PostgreSQL, MySQL), update the `DATABASES` setting in `safenest/settings.py` and install the appropriate database adapter.

---

### Step 7: Create a Superuser (Optional but Recommended)

Create an admin account to access the Django admin panel:

```bash
python manage.py createsuperuser
```

Follow the prompts to enter:
- Username
- Email address (optional)
- Password (will be hidden when typing)

You can access the admin panel at `http://localhost:8001/admin/` after starting the server.

---

### Step 8: Collect Static Files (Production)

If running in production mode (`DEBUG=False`), collect static files:

```bash
python manage.py collectstatic
```

For development (`DEBUG=True`), this step is optional as Django serves static files automatically.

---

### Step 9: Set Up Redis (Optional)

Redis is required for:
- Real-time WebSocket connections (Channels)
- Background task processing (Celery)

**If you installed Redis:**

**Windows:**
- Run Redis server from the installed location or use WSL
- Or start Redis service: `redis-server`

**macOS:**
```bash
brew services start redis
```

**Linux:**
```bash
sudo systemctl start redis
# Or for auto-start on boot:
sudo systemctl enable redis
```

**Note:** If Redis is not running, the server will still start, but WebSocket and Celery features won't work. The project will function normally for basic HTTP requests.

**Verify Redis is running:**
```bash
redis-cli ping
```
Should return `PONG` if Redis is running.

---

### Step 10: Run the Development Server

Start the Django development server:

```bash
python manage.py runserver 8001
```

**Alternative:** To run on the default port (8000):
```bash
python manage.py runserver
```

You should see output like:
```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
January 01, 2025 - 12:00:00
Django version 5.1.1, using settings 'safenest.settings'
Starting development server at http://127.0.0.1:8001/
Quit the server with CTRL-BREAK.
```

---

### Step 11: Access the Application

Open your web browser and navigate to:

- **Main Application:** http://localhost:8001/
- **Admin Panel:** http://localhost:8001/admin/ (use superuser credentials)

---

## 🎯 Quick Start Summary

For experienced developers, here's the condensed version:

```bash
# 1. Clone repository
git clone <repository-url>
cd Safenest2.0-main

# 2. Create and activate virtual environment
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1
# macOS/Linux: source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file with SECRET_KEY and DEBUG=True

# 5. Run migrations
python manage.py migrate

# 6. Create superuser (optional)
python manage.py createsuperuser

# 7. Run server
python manage.py runserver 8001
```

---

## 🛠️ Troubleshooting

### Common Issues and Solutions

#### 1. **ModuleNotFoundError or Import Errors**
**Problem:** Missing dependencies  
**Solution:** 
```bash
pip install -r requirements.txt
```

---

#### 2. **Database Errors**
**Problem:** Database tables don't exist  
**Solution:**
```bash
python manage.py migrate
```

---

#### 3. **Port Already in Use**
**Problem:** Port 8001 is already being used  
**Solution:** 
- Use a different port: `python manage.py runserver 8002`
- Or find and stop the process using port 8001

**Windows:**
```powershell
netstat -ano | findstr :8001
taskkill /PID <process-id> /F
```

**macOS/Linux:**
```bash
lsof -ti:8001 | xargs kill -9
```

---

#### 4. **Redis Connection Errors**
**Problem:** Channels/Celery can't connect to Redis  
**Solution:**
- Install and start Redis (see Step 9)
- Or temporarily disable Redis in `safenest/settings.py` by commenting out Channel Layers and Celery settings

---

#### 5. **Static Files Not Loading**
**Problem:** CSS/JS files return 404  
**Solution:**
```bash
python manage.py collectstatic
```
And ensure `DEBUG=True` in `.env` for development.

---

#### 6. **Permission Denied Errors (macOS/Linux)**
**Problem:** Can't create files or run commands  
**Solution:**
```bash
chmod +x manage.py
sudo chown -R $USER:$USER .
```

---

#### 7. **Virtual Environment Not Activating (Windows)**
**Problem:** Execution policy prevents script running  
**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

#### 8. **OpenRouter API Key Not Working**
**Problem:** AI Assistant features not working  
**Solution:**
- Verify API key is correct in `.env` file
- Check API key has sufficient credits on OpenRouter
- Ensure `.env` file is in project root (same directory as `manage.py`)

---

## 📁 Project Structure

After setup, your project structure should look like:

```
Safenest2.0-main/
├── .env                    # Environment variables (create this)
├── db.sqlite3             # Database (created after migrate)
├── manage.py              # Django management script
├── requirements.txt        # Python dependencies
├── venv/                  # Virtual environment (create this)
├── static/                # Static files (CSS, JS, images)
├── templates/             # HTML templates
├── safenest/              # Main Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── asgi.py
├── accounts/              # User authentication app
├── dashboard/             # Dashboard app
├── devices/               # Smart devices app
├── security/              # Security features app
├── energy/                # Energy monitoring app
├── automation/            # Automation rules app
├── ai_assistant/          # AI Assistant app
├── architecture/          # Architecture design app
└── ... (other apps)
```

---

## 🔐 Security Notes

- **Never commit `.env` file to Git** - Add it to `.gitignore`
- **Never commit `db.sqlite3` to Git** - Add it to `.gitignore`
- **Never commit `venv/` to Git** - Add it to `.gitignore`
- Use strong `SECRET_KEY` in production
- Set `DEBUG=False` in production
- Use environment-specific settings for different deployments

---

## 📚 Additional Resources

- **Django Documentation:** https://docs.djangoproject.com/
- **Channels Documentation:** https://channels.readthedocs.io/
- **Celery Documentation:** https://docs.celeryq.dev/
- **OpenRouter API Docs:** https://openrouter.ai/docs

---

## ✅ Verification Checklist

After completing the setup, verify:

- [ ] Virtual environment is activated (`(venv)` in prompt)
- [ ] All dependencies installed (`pip list` shows Django, etc.)
- [ ] `.env` file created with `SECRET_KEY` and `DEBUG=True`
- [ ] Database migrations completed (`db.sqlite3` exists)
- [ ] Server runs without errors (`python manage.py runserver 8001`)
- [ ] Application loads in browser (http://localhost:8001/)
- [ ] Admin panel accessible (http://localhost:8001/admin/)
- [ ] Static files load correctly (CSS/JS visible)
- [ ] Redis running (if using Channels/Celery features)

---

## 🆘 Need Help?

If you encounter issues not covered in this guide:

1. Check the project's `README.md` for additional information
2. Review Django error messages in the terminal
3. Check browser console for JavaScript errors
4. Verify all steps were completed correctly
5. Ensure Python version is 3.8 or higher
6. Try recreating virtual environment from scratch

---

## 🎉 Success!

If you see the SafeNest homepage in your browser, congratulations! Your setup is complete.

**Next Steps:**
- Create an account at http://localhost:8001/accounts/register/
- Explore the different features (Devices, Energy, Automation, AI Assistant, etc.)
- Check out `QUICK_START.md` for feature walkthrough

**Happy Coding! 🚀**

