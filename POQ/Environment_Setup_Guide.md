# Environment Variables Setup Guide

## What is a `.env` file?

A `.env` file stores **sensitive configuration** that should NOT be committed to Git (like API keys, database passwords).

---

## Required Variables

### 1. **SARVAM_API_KEY** (CRITICAL)
```
SARVAM_API_KEY=your_actual_api_key_here
```

**How to get it:**
1. Go to [dashboard.sarvam.ai](https://dashboard.sarvam.ai)
2. Sign up / Log in
3. Click "API Keys" in the sidebar
4. Click "Generate New Key"
5. Copy the key (starts with `sk-...` or similar)
6. Paste it in `.env`

**Why this exists:**
- Without this, the backend can't call Sarvam AI APIs
- Keeps your key secret (not in code)

**What breaks if missing:**
- ❌ Quick test script fails
- ❌ Backend can't transcribe audio
- ❌ Backend can't analyze calls

---

### 2. **MONGODB_URI** (For Later)
```
MONGODB_URI=mongodb://localhost:27017/call_pulse
```

**What this does:**
- Tells the backend where the database is
- `localhost:27017` = MongoDB running on your computer
- `call_pulse` = database name

**Why this exists:**
- Store call transcripts permanently
- Search past calls
- Track analytics over time

**What breaks if missing:**
- Backend can't save results
- Every restart loses data

**For now:** You can leave this as-is. We'll set up MongoDB later.

---

### 3. **BACKEND_PORT**
```
BACKEND_PORT=8000
```

**What this does:**
- The backend API runs on `http://localhost:8000`

**Why 8000?**
- Standard for FastAPI
- Doesn't conflict with frontend (usually 3000)

**What breaks if changed:**
- Frontend needs to update API URL
- Nothing breaks if you're consistent

---

### 4. **MAX_FILE_SIZE_MB**
```
MAX_FILE_SIZE_MB=100
```

**What this does:**
- Rejects audio files larger than 100MB

**Why this exists:**
- Prevents users from uploading 5GB files
- Protects your server from crashing
- Sarvam API has limits too

**What breaks if too small:**
- Long calls (1+ hour) might be rejected

**What breaks if too large:**
- Server runs out of memory
- Upload takes forever

---

### 5. **RATE_LIMIT_PER_MINUTE**
```
RATE_LIMIT_PER_MINUTE=10
```

**What this does:**
- Allows max 10 API requests per minute per user

**Why this exists:**
- Prevents one user from exhausting your Sarvam credits
- Protects against accidental infinite loops
- Standard practice for APIs

**What breaks if too low:**
- Legitimate users get blocked

**What breaks if too high:**
- Your API bill explodes
- Sarvam might throttle you

---

## How the Backend Uses `.env`

```python
import os
from dotenv import load_dotenv

load_dotenv()  # Reads .env file

api_key = os.getenv("SARVAM_API_KEY")
client = SarvamAI(api_subscription_key=api_key)
```

**What happens:**
1. `load_dotenv()` reads `.env` file
2. `os.getenv("SARVAM_API_KEY")` gets the value
3. Never hardcode secrets in code!

---

## Security Best Practices

### ✅ DO:
- Add `.env` to `.gitignore` (already done)
- Create `.env.example` with dummy values (for teammates)
- Use different keys for dev/production

### ❌ DON'T:
- Commit `.env` to Git
- Share your API key publicly
- Hardcode keys in code

---

## Troubleshooting

**Q: "SARVAM_API_KEY not found"**
- Check `.env` is in the root directory (`e:\Sarvam AI\.env`)
- Check there are no typos (`SARVAM_API_KEY` not `SARVAM_API_KEy`)
- Check there are no spaces (`SARVAM_API_KEY=abc` not `SARVAM_API_KEY = abc`)

**Q: "Invalid API key"**
- Copy the key again from dashboard
- Make sure you copied the full key
- Check if the key expired

**Q: "MongoDB connection failed"**
- We haven't set up MongoDB yet, ignore for now
- We'll install it when we build the backend

---

## Next Steps

1. **Get your Sarvam API key** from dashboard
2. **Update `.env`** with your actual key
3. **Test the quick script**: `python quick_test.py`
4. **If it works**, you're ready for backend development!

---

## Interview Question

**Interviewer:** "Why use environment variables instead of hardcoding?"

**You:**
> "Environment variables separate configuration from code. This allows the same codebase to run in different environments (dev, staging, production) with different settings. It also keeps secrets like API keys out of version control, preventing accidental exposure. For example, if I hardcoded my Sarvam API key and pushed to GitHub, anyone could steal it and drain my credits. With `.env` and `.gitignore`, the key stays local and secure."
