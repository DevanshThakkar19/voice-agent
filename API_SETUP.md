# 🔑 API Key Setup Guide

## Quick Setup Steps

### 1. Get Your OpenAI API Key (FREE)

1. **Visit**: https://platform.openai.com
2. **Sign up/Login** with your email (or Google/GitHub)
3. **Navigate**: Click your profile icon (top right) → "View API keys"
4. **Create Key**: Click "Create new secret key"
5. **Copy the key** (starts with `sk-`) - You'll only see it once!

**Free Credits**: New accounts get $5 free credits (usually lasts for many conversations!)

### 2. Add Key to Your Project

The `.env` file is located at:
```
/Users/devanshthakkar/voice_agent/.env
```

**Edit the file** and replace:
```
OPENAI_API_KEY=your_openai_api_key_here
```

With your actual key:
```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx
```

### 3. Restart the Backend

After adding your API key, restart the backend server:

```bash
# Stop the current backend (Ctrl+C in terminal where it's running)
# Then restart:
cd /Users/devanshthakkar/voice_agent/backend
source ../venv/bin/activate
python main.py
```

Or just refresh your browser - the backend will pick up the new key automatically if it's reloading!

### 4. Test It!

Once restarted, try asking:
- "What's your name?"
- "Tell me a joke"
- "What's the weather like?"

## What Happens With API Key?

✅ **Better Speech Recognition** - More accurate transcription  
✅ **Smart AI Responses** - Real GPT-powered conversations  
✅ **Context Understanding** - Remembers what you talked about  
✅ **Natural Conversations** - Like talking to a real assistant  

## Without API Key (Current State)

The agent still works but uses:
- Local Whisper (good but slower)
- Simple echo responses (no AI)

## Troubleshooting

**"Invalid API key" error?**
- Check for extra spaces in `.env` file
- Make sure key starts with `sk-`
- Verify key is active at platform.openai.com

**Still seeing fallback responses?**
- Restart the backend server
- Check `.env` file is in the correct location
- Verify the key is on a single line (no line breaks)

## Security Note

- Never commit `.env` to git (it's in `.gitignore`)
- Keep your API key private
- Monitor usage at platform.openai.com/usage








