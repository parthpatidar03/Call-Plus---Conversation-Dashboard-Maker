"""
Call Pulse - FastAPI Backend
Handles file uploads, Sarvam AI integration, and analysis
"""

import os
import json
import time
from pathlib import Path
from typing import Optional, List
from datetime import datetime

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from sarvamai import SarvamAI

# Load environment variables
load_dotenv()

# Initialize FastAPI
app = FastAPI(title="Call Pulse API", version="1.0.0")

# CORS - Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Sarvam client
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
if not SARVAM_API_KEY:
    raise ValueError("SARVAM_API_KEY not found in .env file!")

client = SarvamAI(api_subscription_key=SARVAM_API_KEY)

# Configuration
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# In-memory storage for job status (replace with database later)
jobs_db = {}

# Models
class JobStatus(BaseModel):
    job_id: str
    status: str  # "processing", "completed", "failed"
    progress: int
    message: str
    result: Optional[dict] = None
    error: Optional[str] = None

class AnalysisResult(BaseModel):
    transcript: str
    analysis: str
    speaker_times: dict
    metadata: dict

# =============================================
# ENDPOINTS
# =============================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "message": "Call Pulse API is running!",
        "version": "1.0.0"
    }

@app.post("/upload")
async def upload_audio(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    Upload an audio file for transcription and analysis
    """
    # Validate file type
    if not file.filename.endswith(('.mp3', '.wav', '.m4a')):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only MP3, WAV, and M4A are supported."
        )
    
    # Generate unique job ID
    job_id = f"job_{int(time.time() * 1000)}"
    
    # Save uploaded file
    file_path = UPLOAD_DIR / f"{job_id}_{file.filename}"
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Initialize job status
    jobs_db[job_id] = {
        "job_id": job_id,
        "status": "processing",
        "progress": 0,
        "message": "File uploaded, starting transcription...",
        "filename": file.filename,
        "file_path": str(file_path),
        "created_at": datetime.now().isoformat()
    }
    
    # Start background processing
    background_tasks.add_task(process_audio, job_id, str(file_path))
    
    return {
        "job_id": job_id,
        "status": "processing",
        "message": "File uploaded successfully. Processing started."
    }

@app.get("/status/{job_id}")
async def get_job_status(job_id: str):
    """
    Get the status of a processing job
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return jobs_db[job_id]

@app.get("/results/{job_id}")
async def get_results(job_id: str):
    """
    Get the complete results for a completed job
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs_db[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Job is not completed yet. Current status: {job['status']}"
        )
    
    return job.get("result", {})

@app.get("/jobs")
async def list_jobs():
    """
    List all jobs (recent first)
    """
    jobs_list = sorted(
        jobs_db.values(),
        key=lambda x: x.get("created_at", ""),
        reverse=True
    )
    return {"jobs": jobs_list[:20]}  # Return last 20 jobs

# =============================================
# BACKGROUND PROCESSING
# =============================================

async def process_audio(job_id: str, file_path: str):
    """
    Background task to process audio file with Sarvam AI
    """
    try:
        # Update status
        jobs_db[job_id]["progress"] = 10
        jobs_db[job_id]["message"] = "Creating transcription job..."
        
        # Create Sarvam transcription job
        job = client.speech_to_text_translate_job.create_job(
            model="saaras:v3",
            with_diarization=True,
        )
        
        jobs_db[job_id]["progress"] = 20
        jobs_db[job_id]["message"] = "Uploading to Sarvam AI..."
        
        # Upload file
        job.upload_files(file_paths=[file_path], timeout=300)
        
        jobs_db[job_id]["progress"] = 30
        jobs_db[job_id]["message"] = "Starting transcription..."
        
        # Start job
        job.start()
        
        jobs_db[job_id]["progress"] = 40
        jobs_db[job_id]["message"] = "Transcribing audio (this may take 1-3 minutes)..."
        
        # Wait for completion
        job.wait_until_complete()
        
        if job.is_failed():
            raise Exception("Sarvam transcription job failed")
        
        jobs_db[job_id]["progress"] = 60
        jobs_db[job_id]["message"] = "Downloading transcription..."
        
        # Download results
        output_dir = OUTPUT_DIR / job_id
        output_dir.mkdir(exist_ok=True)
        job.download_outputs(output_dir=str(output_dir))
        
        jobs_db[job_id]["progress"] = 70
        jobs_db[job_id]["message"] = "Parsing transcription..."
        
        # Parse transcription
        result = parse_transcription(output_dir)
        
        jobs_db[job_id]["progress"] = 80
        jobs_db[job_id]["message"] = "Analyzing with AI..."
        
        # Analyze with LLM
        analysis = analyze_transcription(result["transcript"])
        
        jobs_db[job_id]["progress"] = 100
        jobs_db[job_id]["status"] = "completed"
        jobs_db[job_id]["message"] = "Analysis complete!"
        jobs_db[job_id]["result"] = {
            "transcript": result["transcript"],
            "speaker_times": result["speaker_times"],
            "analysis": analysis,
            "metadata": {
                "job_id": job_id,
                "completed_at": datetime.now().isoformat(),
                "total_speakers": len(result["speaker_times"])
            }
        }
        
    except Exception as e:
        jobs_db[job_id]["status"] = "failed"
        jobs_db[job_id]["message"] = f"Error: {str(e)}"
        jobs_db[job_id]["error"] = str(e)

def parse_transcription(output_dir: Path) -> dict:
    """
    Parse the downloaded transcription JSON
    """
    # Find JSON file
    json_files = list(output_dir.glob("*.json"))
    if not json_files:
        raise Exception("No transcription JSON found")
    
    with open(json_files[0], "r", encoding="utf-8") as f:
        data = json.load(f)
    
    diarized = data.get("diarized_transcript", {}).get("entries", [])
    
    if not diarized:
        # No diarization, use plain transcript
        return {
            "transcript": data.get("transcript", ""),
            "speaker_times": {}
        }
    
    # Build speaker-wise transcript
    lines = []
    speaker_times = {}
    
    for entry in diarized:
        speaker = entry["speaker_id"]
        text = entry["transcript"]
        lines.append(f"{speaker}: {text}")
        
        # Calculate speaking time
        start = entry.get("start_time_seconds", 0)
        end = entry.get("end_time_seconds", 0)
        duration = end - start
        speaker_times[speaker] = speaker_times.get(speaker, 0.0) + duration
    
    transcript = "\n".join(lines)
    
    return {
        "transcript": transcript,
        "speaker_times": speaker_times
    }

def analyze_transcription(transcript: str) -> str:
    """
    Analyze the transcript using Sarvam LLM
    """
    analysis_prompt = f"""
Analyze this call transcription and provide insights in clean, readable format WITHOUT markdown symbols.

TRANSCRIPTION:
{transcript}

Please provide a structured analysis:

1. Customer & Agent: Identify who is the customer and who is the agent

2. Main Issue: What is the customer's primary concern or query?

3. Resolution: How was it resolved?

4. Sentiment: Customer satisfaction level (Positive/Negative/Neutral)

5. Key Insights: Any important observations or action items

Format your response with clear headers but DO NOT use asterisks (**) or other markdown symbols. Use plain text only.
"""
    
    messages = [
        {
            "role": "system",
            "content": "You are a call analytics expert. Provide clear, structured insights in plain text format without markdown symbols like ** or *. Use simple text formatting only."
        },
        {
            "role": "user",
            "content": analysis_prompt
        }
    ]
    
    response = client.chat.completions(messages=messages)
    analysis = response.choices[0].message.content
    
    return analysis

# =============================================
# RUN SERVER
# =============================================

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("BACKEND_PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
