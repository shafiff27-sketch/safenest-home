# OpenRouter API Key Setup Guide

## 🎯 Quick Start

The SafeNest AI Chat is fully implemented and working! However, to use the real AI responses (instead of fallback responses), you need a valid OpenRouter API key.

## 📋 Step-by-Step Setup

### Step 1: Create OpenRouter Account
1. Go to https://openrouter.ai/
2. Click "Sign Up" or "Log In"
3. Create a new account or log in with existing credentials
4. Verify your email if required

### Step 2: Generate API Key
1. After logging in, go to https://openrouter.ai/keys
2. Click "Create Key" or "New Key"
3. Give it a name like "SafeNest"
4. Copy the generated key (starts with `sk-or-v1-`)
5. **Important**: Save this key somewhere safe - you won't see it again!

### Step 3: Update .env File
1. Open `.env` file in your project root
2. Find the line: `OPENROUTER_API_KEY=sk-or-v1-...`
3. Replace it with your new key:
   ```
   OPENROUTER_API_KEY=sk-or-v1-your-actual-key-here
   ```
4. Save the file

### Step 4: Restart Server
1. Stop the running server (Ctrl+C)
2. Start it again:
   ```
   python manage.py runserver 0.0.0.0:8001
   ```
3. You should see: `✅ OpenRouter API Key loaded: ***xxxx`

### Step 5: Test the AI Chat
1. Go to http://localhost:8001/ai/
2. Send a test message
3. You should get real AI responses now!

## 💰 Pricing

### Free Models Available
- **meta-llama/llama-3.1-8b-instruct:free** (Currently configured)
- **meta-llama/llama-2-7b-chat:free**
- Other free models available

### Paid Models (Optional)
- OpenAI GPT-4o
- Anthropic Claude 3.5 Sonnet
- Google Gemini
- And many more...

**Note**: Free models are sufficient for SafeNest AI Chat

## 🔍 Verify Setup

### Check if API Key is Working
1. Open browser console (F12)
2. Go to http://localhost:8001/ai/
3. Send a message
4. Check the response:
   - If you get AI response → ✅ Working!
   - If you get fallback response → ❌ API key issue

### Check Server Logs
Look for these messages:
- `✅ OpenRouter API Key loaded: ***xxxx` → Key is loaded
- `❌ OpenRouter API error: 401` → Key is invalid
- `❌ Request error:` → Connection issue

## 🆘 Troubleshooting

### Issue: "User not found" Error
**Cause**: API key is invalid or from deleted account
**Solution**: 
1. Generate a new key from https://openrouter.ai/keys
2. Update `.env` file
3. Restart server

### Issue: "No auth credentials found" Error
**Cause**: API key format is wrong
**Solution**:
1. Verify key starts with `sk-or-v1-`
2. Check for extra spaces or line breaks
3. Make sure entire key is on one line in `.env`

### Issue: Connection Timeout
**Cause**: Network issue or OpenRouter is down
**Solution**:
1. Check internet connection
2. Try again in a few moments
3. Check https://status.openrouter.ai/

### Issue: Still Getting Fallback Responses
**Cause**: API key not loaded or invalid
**Solution**:
1. Verify `.env` file has correct key
2. Restart server
3. Check server logs for errors
4. Try a different API key

## 📊 Current Configuration

**Model**: meta-llama/llama-3.1-8b-instruct:free
**Max Tokens**: 500
**Temperature**: 0.7
**Timeout**: 30 seconds
**History**: Last 10 messages

## 🎨 Customization

To use a different model, edit `safenest/settings.py`:

```python
AI_ASSISTANT_SETTINGS = {
    'DEFAULT_MODEL': 'meta-llama/llama-3.1-8b-instruct:free',  # Change this
    'FALLBACK_MODEL': 'meta-llama/llama-2-7b-chat:free',
    'MAX_TOKENS': 500,
    'TEMPERATURE': 0.7,
    'TOP_P': 0.9,
    'TIMEOUT': 30,
    'MAX_HISTORY_MESSAGES': 10,
}
```

Available free models:
- `meta-llama/llama-3.1-8b-instruct:free`
- `meta-llama/llama-2-7b-chat:free`
- `mistralai/mistral-7b-instruct:free`
- And more at https://openrouter.ai/models

## ✅ Verification Checklist

- [ ] Created OpenRouter account
- [ ] Generated API key
- [ ] Updated `.env` file
- [ ] Restarted server
- [ ] See "✅ OpenRouter API Key loaded" in logs
- [ ] Sent test message
- [ ] Got real AI response (not fallback)
- [ ] Chat history works
- [ ] Multiple messages work

## 🎉 Success!

Once you see real AI responses in the chat, you're all set! The SafeNest AI Chat is now fully functional with real AI capabilities.

## 📞 Need Help?

1. Check the troubleshooting section above
2. Review server logs for error messages
3. Verify `.env` file format
4. Try a fresh API key from OpenRouter
5. Check internet connection

---

**Status**: Ready for API key configuration
**Last Updated**: November 3, 2025

