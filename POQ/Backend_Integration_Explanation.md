# Backend Code Explanation - Full Application Flow

## What We Built

A **complete full-stack application** with:
- **Frontend**: HTML/CSS/JS (Sarvam-inspired design)
- **Backend**: FastAPI (async Python web server)
- **AI Integration**: Sarvam AI SDK for STT + LLM

---

## The Complete Data Flow

```
User drops audio file (MP3)
    ↓
Frontend (script.js) validates file
    ↓
POST /upload to FastAPI backend
    ↓
Backend saves file to uploads/ folder
    ↓
Backend creates background task
    ↓
Returns job_id to frontend immediately
    ↓
Frontend polls GET /status/{job_id} every 3 seconds
    ↓
Backend sends file to Sarvam AI
    ↓
Sarvam transcribes (with speaker diarization)
    ↓
Backend downloads transcription JSON
    ↓
Backend parses speaker-wise conversation
    ↓
Backend sends transcript to Sarvam LLM
    ↓
LLM analyzes: sentiment, issue, resolution
    ↓
Backend stores result in memory
    ↓
Frontend fetches GET /results/{job_id}
    ↓
Modal pops up with transcript + analysis
```

---

## backend/main.py Breakdown

### 1. **FastAPI Initialization**
```python
app = FastAPI(title="Call Pulse API", version="1.0.0")
```

**What this does:**
- Creates a web server application
- Auto-generates API documentation at `/docs`

**Why FastAPI?**
- Async support (handles long-running tasks)
- Fast performance (comparable to Node.js)
- Auto data validation with Pydantic

---

### 2. **CORS Middleware**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**What this does:**
- Allows frontend (localhost:file) to make requests to backend (localhost:8000)
- Without this, browser blocks requests (security policy)

**Why `allow_origins=["*"]`?**
- In production, you'd specify your exact frontend URL
- `*` = allow all (fine for local dev)

**What breaks if removed:**
- Frontend gets CORS error
- No API calls work

---

### 3. **Upload Endpoint**
```python
@app.post("/upload")
async def upload_audio(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
```

**What this does:**
1. Receives audio file from frontend
2. Validates file type (.mp3, .wav, .m4a)
3. Saves to `uploads/` folder
4. Creates unique job_id
5. Adds `process_audio()` to background tasks
6. Returns job_id immediately (doesn't wait)

**Why background tasks?**
- Transcription takes 1-3 minutes
- Can't make user wait for HTTP response
- FastAPI continues processing in background

**What breaks if we don't use background tasks:**
- Request times out (HTTP has 30-60 sec limit)
- User sees error even though processing works

---

### 4. **Background Processing Function**
```python
async def process_audio(job_id: str, file_path: str):
    # 1. Create Sarvam job
    job = client.speech_to_text_translate_job.create_job(
        model="saaras:v3",
        mode="translate",
        with_diarization=True,
    )
    
    # 2. Upload file to Sarvam cloud
    job.upload_files(file_paths=[file_path], timeout=300)
    
    # 3. Start transcription
    job.start()
    
    # 4. Wait for completion
    job.wait_until_complete()
    
    # 5. Download results
    job.download_outputs(output_dir=output_dir)
    
    # 6. Parse transcription
    result = parse_transcription(output_dir)
    
    # 7. Analyze with LLM
    analysis = analyze_transcription(result["transcript"])
    
    # 8. Store in jobs_db
    jobs_db[job_id]["result"] = {
        "transcript": result["transcript"],
        "analysis": analysis,
        ...
    }
```

**What happens:**
- Runs in background while user waits
- Updates `jobs_db` dictionary with progress
- Frontend polls `/status/{job_id}` to get updates

**Why `await job.wait_until_complete()`?**
- Sarvam processing is async
- We pause until it's done
- Other requests can still be handled

---

### 5. **Status Endpoint (Polling)**
```python
@app.get("/status/{job_id}")
async def get_job_status(job_id: str):
    return jobs_db[job_id]
```

**What this does:**
- Frontend calls this every 3 seconds
- Returns current progress: 10%, 30%, 60%, 100%
- Returns status: "processing", "completed", "failed"

**Why polling instead of WebSockets?**
- Simpler to implement
- Works with static HTML (no complex setup)
- Fine for 1-3 minute tasks

**What breaks if we poll too fast:**
- Server gets overwhelmed
- Wastes bandwidth

**What breaks if we poll too slow:**
- User waits longer for results
- Feels unresponsive

---

### 6. **Parse Transcription**
```python
def parse_transcription(output_dir: Path) -> dict:
    # Find JSON file
    json_files = list(output_dir.glob("*.json"))
    with open(json_files[0], "r") as f:
        data = json.load(f)
    
    # Extract diarized entries
    diarized = data.get("diarized_transcript", {}).get("entries", [])
    
    # Build speaker-wise transcript
    for entry in diarized:
        speaker = entry["speaker_id"]  # "SPEAKER_00", "SPEAKER_01"
        text = entry["transcript"]
        lines.append(f"{speaker}: {text}")
    
    return {"transcript": transcript, "speaker_times": speaker_times}
```

**What this does:**
- Reads Sarvam's JSON output
- Converts to human-readable format:
  ```
  SPEAKER_00: Hello, how can I help you?
  SPEAKER_01: I need to return a product.
  SPEAKER_00: Sure, what's your order number?
  ```

**Why diarization matters:**
- Distinguishes customer vs agent
- Calculates who spoke more
- Essential for sentiment analysis

---

### 7. **LLM Analysis**
```python
def analyze_transcription(transcript: str) -> str:
    analysis_prompt = f"""
    Analyze this call transcription:
    {transcript}
    
    1. Who is customer/agent?
    2. Main issue?
    3. Resolution?
    4. Sentiment?
    5. Key insights?
    """
    
    messages = [
        {"role": "system", "content": "You are a call analytics expert."},
        {"role": "user", "content": analysis_prompt}
    ]
    
    response = client.chat.completions(messages=messages)
    return response.choices[0].message.content
```

**What this does:**
- Sends transcript to Sarvam LLM
- Gets structured analysis back

**Why this is "prompt engineering" not "fine-tuning":**
- We're customizing the prompt
- Not retraining the model (no access to that)
- This is what users call "fine-tuning" in practice

**What breaks if prompt is bad:**
- LLM gives generic/wrong answers
- Doesn't extract insights

---

## frontend/script.js Breakdown

### 1. **File Upload**
```javascript
async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData
    });
    
    const data = await response.json();
    currentJobId = data.job_id;
    startPolling(currentJobId);
}
```

**What this does:**
- Wraps file in FormData (multipart/form-data)
- Sends to backend via POST
- Gets job_id back
- Starts polling

---

### 2. **Polling**
```javascript
function startPolling(jobId) {
    pollingInterval = setInterval(async () => {
        const response = await fetch(`${API_URL}/status/${jobId}`);
        const data = await response.json();
        
        updateProgressUI(data);
        
        if (data.status === 'completed') {
            clearInterval(pollingInterval);
            showResults(jobId);
        }
    }, 3000);  // Every 3 seconds
}
```

**What this does:**
- Calls `/status/{job_id}` every 3 seconds
- Updates UI with progress
- When complete, fetches results

**Why `clearInterval`?**
- Stops polling when done
- Prevents memory leak

---

### 3. **Results Modal**
```javascript
function displayResults(data) {
    const modal = document.createElement('div');
    // ... create modal HTML
    modal.innerHTML = `
        <h2>📊 Analysis Results</h2>
        <div>Transcript: ${data.transcript}</div>
        <div>Analysis: ${data.analysis}</div>
    `;
    document.body.appendChild(modal);
}
```

**What this does:**
- Creates a modal overlay
- Shows transcript, speaker times, analysis
- User can close it

---

## Interview Questions

### Q: Why use background tasks?
**A:** Transcription takes 1-3 minutes. HTTP requests timeout after 30-60 seconds. Background tasks let us return a job_id immediately and process asynchronously.

### Q: Why polling instead of WebSockets?
**A:** Simpler for MVP. Polling works with static HTML. WebSockets need persistent connections and are overkill for 1-3 minute tasks checked every 3 seconds.

### Q: Why in-memory storage (`jobs_db`)?
**A:** Fast prototyping. Later, we'll move to MongoDB for persistence. If the server restarts, jobs are lost—acceptable for MVP.

### Q: How does CORS work?
**A:** Browser blocks requests from different origins (security). CORS middleware tells browser "localhost:8000 allows requests from file://". Without it, frontend can't call backend.

### Q: What's the difference between STT and LLM?
**A:** STT (Speech-to-Text) converts audio to text with speaker labels. LLM (Large Language Model) understands and analyzes the text for insights. Two separate Sarvam APIs.

---

## What Could Break?

| Issue | Cause | Solution |
|-------|-------|----------|
| "Backend offline" | Didn't run `python main.py` | Start backend server |
| "SARVAM_API_KEY not found" | Missing `.env` file | Add API key to `.env` |
| "Upload failed" | File too large (>100MB) | Compress audio file |
| "CORS error" | CORS not configured | Check CORS middleware |
| "Processing stuck" | Sarvam API down | Check Sarvam status |
| "Job not found" | Server restarted | Re-upload file |

---

## Next Steps (Future Enhancements)

1. **Add MongoDB** for persistent storage
2. **Add authentication** with JWT tokens
3. **Add dashboard** to view call history
4. **Add search** to find past calls
5. **Deploy** to cloud (Vercel frontend + Railway backend)

---

**Now you can explain every line of code in an interview!**
