# 🚀 Run the Full Application

## Prerequisites
1. ✅ Sarvam API key in `.env` file
2. ✅ Python 3.8+ installed

---

## Step 1: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

This installs:
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `sarvamai` - Sarvam AI SDK
- `python-multipart` - File upload support
- `python-dotenv` - Environment variables

---

## Step 2: Start the Backend Server

```bash
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

**Keep this terminal open!**

---

## Step 3: Open the Frontend

1. Open File Explorer
2. Navigate to `e:\Sarvam AI\frontend\`
3. Double-click `index.html`

The page will open in your default browser.

---

## Step 4: Test the Application

### Upload a Call Recording:
1. Click "Choose File" or drag & drop an audio file
2. Supported formats: MP3, WAV, M4A
3. Max size: 100MB
4. Watch the progress: "Uploading → Transcribing → Analyzing"

### Expected Flow:
```
📤 Upload → ⏳ Processing (1-3 min) → ✅ Results Modal
```

### What You'll See:
- **Transcript**: Speaker-wise conversation
- **Speaker Times**: How long each person spoke
- **AI Analysis**: Customer issue, sentiment, resolution

---

## Troubleshooting

### ❌ "Backend is offline"
**Solution:** Make sure you ran `python main.py` in the `backend` folder

### ❌ "SARVAM_API_KEY not found"
**Solution:** 
1. Check `.env` file exists in root (`e:\Sarvam AI\.env`)
2. Make sure it has: `SARVAM_API_KEY=your_actual_key`

### ❌ "Upload failed"
**Possible causes:**
- File too large (>100MB)
- Wrong format (only MP3, WAV, M4A)
- Backend not running

### ❌ "Processing failed"
**Check:**
- Sarvam API key is valid
- Audio file is not corrupted
- Your internet connection is stable

---

## Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│  Frontend   │ =====>  │   FastAPI    │ =====>  │  Sarvam AI  │
│ (index.html)│  HTTP   │ (main.py)    │   API   │   (Cloud)   │
└─────────────┘         └──────────────┘         └─────────────┘
                               │
                               ▼
                        ┌──────────────┐
                        │ Local Storage│
                        │ (uploads/)   │
                        └──────────────┘
```

---

## API Endpoints

Test manually with browser or Postman:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `http://localhost:8000/` | GET | Health check |
| `http://localhost:8000/upload` | POST | Upload audio file |
| `http://localhost:8000/status/{job_id}` | GET | Check job status |
| `http://localhost:8000/results/{job_id}` | GET | Get analysis results |
| `http://localhost:8000/jobs` | GET | List all jobs |

---

## What's Happening Behind the Scenes?

1. **Upload**: Frontend sends audio to backend
2. **Save**: Backend saves file to `uploads/` folder
3. **Job Create**: Creates Sarvam AI transcription job
4. **Upload to Sarvam**: Sends audio to Sarvam cloud
5. **Wait**: Polls Sarvam until transcription is ready
6. **Download**: Gets transcription JSON from Sarvam
7. **Parse**: Extracts speaker-wise text
8. **Analyze**: Sends transcript to Sarvam LLM
9. **Store**: Saves results in memory (later: MongoDB)
10. **Return**: Frontend displays results

---

## Sample Audio Files

If you don't have an audio file, download samples:
- [Sarvam Cookbook Samples](https://github.com/sarvamai/sarvam-ai-cookbook/tree/main/sample_data/call_analytics_audios)

---

## Next Steps (Future Enhancements)

- [ ] Add MongoDB for persistent storage
- [ ] Add user authentication
- [ ] Add dashboard with call history
- [ ] Add search and filters
- [ ] Deploy to cloud (Vercel + Railway)

---

## Stop the Server

Press `Ctrl + C` in the terminal running the backend.

---

**Questions?** Check `POQ/` folder for detailed explanations!
