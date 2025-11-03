# 🤖 SafeNest AI Chat - Quick Reference

## ⚡ Quick Start

### 1. Start Server
```bash
cd c:\Users\Shafi\OneDrive\Documents\Safenest2.0-main
.\.venv\Scripts\Activate.ps1
python manage.py runserver 0.0.0.0:8001
```

### 2. Access Chat
- Go to: `http://localhost:8001/ai/`
- Log in with your credentials
- Start chatting!

### 3. Enable Real AI (Optional)
1. Get API key from https://openrouter.ai/keys
2. Update `.env` file with your key
3. Restart server
4. Done!

---

## 📝 What You Can Ask

### Smart Home
- "Turn on the lights"
- "Set temperature to 22°C"
- "Lock the doors"
- "Show device status"

### Energy
- "What's my energy usage?"
- "Energy saving tips"
- "Show consumption breakdown"
- "Reduce my energy bill"

### Security
- "Check security status"
- "Arm the alarm"
- "Show camera feed"
- "Security recommendations"

### Architecture
- "Design advice for my room"
- "Space planning tips"
- "Interior design ideas"
- "Layout recommendations"

### Automation
- "Create a morning routine"
- "Set up automation"
- "Schedule devices"
- "Create scenes"

### General
- "Hello" / "Hi"
- "What can you do?"
- "Help"
- "Tell me about SafeNest"

---

## 🔧 Configuration

### Current Settings
```
Model: meta-llama/llama-3.1-8b-instruct:free
Max Tokens: 500
Temperature: 0.7
Timeout: 30 seconds
History: Last 10 messages
```

### Change Model
Edit `safenest/settings.py`:
```python
'DEFAULT_MODEL': 'meta-llama/llama-3.1-8b-instruct:free'
```

Available free models:
- `meta-llama/llama-3.1-8b-instruct:free`
- `meta-llama/llama-2-7b-chat:free`
- `mistralai/mistral-7b-instruct:free`

---

## 🐛 Troubleshooting

### Chat Not Working
1. Check server is running
2. Check you're logged in
3. Check browser console (F12)
4. Restart server

### Getting Fallback Responses
1. API key might be invalid
2. Check `.env` file
3. Get new key from https://openrouter.ai/keys
4. Update `.env` and restart

### Server Won't Start
1. Port 8001 might be in use
2. Kill existing process
3. Try different port: `python manage.py runserver 0.0.0.0:8002`

### Messages Not Sending
1. Check internet connection
2. Check browser console for errors
3. Verify CSRF token is present
4. Try refreshing page

---

## 📊 Status Indicators

### ✅ Working
- Chat interface loads
- Messages can be sent
- Responses appear
- Sidebar persists
- Authentication works

### ⚠️ Needs Configuration
- Real AI responses (need valid API key)
- OpenRouter integration (need API key)

---

## 🎯 Files to Know

### Backend
- `ai_assistant/views.py` - Chat logic
- `ai_assistant/urls.py` - Routes

### Frontend
- `templates/ai_assistant/index.html` - Chat UI

### Config
- `safenest/settings.py` - Settings
- `.env` - Environment variables

---

## 📱 Features

✅ Real-time chat
✅ Message history
✅ Typing indicator
✅ Error handling
✅ Fallback responses
✅ Domain-specific AI
✅ Secure (CSRF protected)
✅ Responsive design
✅ Persistent sidebar

---

## 🔐 Security

- Login required
- CSRF token protection
- Input validation
- Error sanitization
- Timeout protection

---

## 💡 Tips

1. **Clear Chat**: Refresh page to clear history
2. **Check Logs**: Server logs show what's happening
3. **Test Fallback**: Try different keywords
4. **Monitor Performance**: Check browser console
5. **Save API Key**: Don't lose your OpenRouter key!

---

## 📞 Need Help?

1. Check `FINAL_AI_CHAT_SUMMARY.md`
2. Check `OPENROUTER_API_KEY_SETUP.md`
3. Check `AI_CHAT_IMPLEMENTATION_SUMMARY.md`
4. Check server logs
5. Check browser console (F12)

---

## ✅ Verification Checklist

- [ ] Server running on port 8001
- [ ] Can access `/ai/` page
- [ ] Can log in
- [ ] Chat interface visible
- [ ] Can type messages
- [ ] Can send messages
- [ ] Responses appear
- [ ] Sidebar visible
- [ ] No console errors

---

## 🎉 You're All Set!

The SafeNest AI Chat is ready to use. Start chatting now!

**Current Status**: ✅ Fully Functional
**Mode**: Fallback responses (intelligent keyword-based)
**Ready for**: Real AI with valid OpenRouter API key

---

**Last Updated**: November 3, 2025

