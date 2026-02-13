"""
Sarvam AI Quick Test Script
30-minute validation of STT + LLM integration

Usage:
1. pip install sarvamai pydub
2. Set your API key below
3. Place an audio file in the same directory or use the sample URL
4. Run: python quick_test.py
"""

import os
import json
from pathlib import Path
from sarvamai import SarvamAI

# ============================================
# CONFIGURATION
# ============================================
API_KEY = "YOUR_SARVAM_AI_API_KEY"  # Replace with your actual key
AUDIO_FILE = "sample_audio.mp3"  # Replace with your audio file path
OUTPUT_DIR = "test_outputs"

# ============================================
# SETUP
# ============================================
Path(OUTPUT_DIR).mkdir(exist_ok=True)
client = SarvamAI(api_subscription_key=API_KEY)

print("=" * 60)
print("🚀 SARVAM AI QUICK TEST")
print("=" * 60)

# ============================================
# STEP 1: Upload & Transcribe Audio
# ============================================
print("\n📤 Step 1: Uploading audio file...")

try:
    # Check if file exists
    if not os.path.exists(AUDIO_FILE):
        print(f"❌ Error: Audio file '{AUDIO_FILE}' not found!")
        print("\n💡 Options:")
        print("   1. Place an audio file (MP3/WAV) in this directory")
        print("   2. Update AUDIO_FILE variable with the correct path")
        print("   3. Download sample from: https://github.com/sarvamai/sarvam-ai-cookbook/tree/main/sample_data/call_analytics_audios")
        exit(1)
    
    # Create transcription job
    print(f"   Using file: {AUDIO_FILE}")
    job = client.speech_to_text_translate_job.create_job(
        model="saaras:v3",
        mode="translate",  # Translates to English if audio is in Indian language
        with_diarization=True,  # Identifies different speakers
    )
    
    print(f"   Job ID: {job.job_id}")
    
    # Upload file
    print("   Uploading...")
    job.upload_files(file_paths=[AUDIO_FILE], timeout=300)
    
    # Start processing
    print("   Starting transcription...")
    job.start()
    
    # Wait for completion
    print("   ⏳ Waiting for transcription (this may take 1-3 minutes)...")
    job.wait_until_complete()
    
    if job.is_failed():
        print("   ❌ Transcription failed!")
        exit(1)
    
    # Download results
    print("   ✅ Transcription complete! Downloading results...")
    job.download_outputs(output_dir=OUTPUT_DIR)
    
    print(f"   📁 Results saved to: {OUTPUT_DIR}/")

except Exception as e:
    print(f"❌ Error during transcription: {e}")
    exit(1)

# ============================================
# STEP 2: Parse Transcription
# ============================================
print("\n📝 Step 2: Parsing transcription...")

try:
    # Find the JSON file
    json_files = list(Path(OUTPUT_DIR).glob("*.json"))
    if not json_files:
        print("❌ No transcription JSON found!")
        exit(1)
    
    json_file = json_files[0]
    print(f"   Reading: {json_file.name}")
    
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Extract diarized transcript
    diarized = data.get("diarized_transcript", {}).get("entries", [])
    
    if not diarized:
        print("   ⚠️  No diarization data found. Using plain transcript.")
        transcript_text = data.get("transcript", "")
        conversation = f"SPEAKER: {transcript_text}"
    else:
        # Build speaker-wise conversation
        lines = []
        speaker_times = {}
        
        for entry in diarized:
            speaker = entry["speaker_id"]
            text = entry["transcript"]
            lines.append(f"{speaker}: {text}")
            
            # Track speaking time
            start = entry.get("start_time_seconds", 0)
            end = entry.get("end_time_seconds", 0)
            duration = end - start
            speaker_times[speaker] = speaker_times.get(speaker, 0.0) + duration
        
        conversation = "\n".join(lines)
        
        # Save conversation
        conv_file = Path(OUTPUT_DIR) / "conversation.txt"
        with open(conv_file, "w", encoding="utf-8") as f:
            f.write(conversation)
        
        print(f"   ✅ Conversation saved to: {conv_file}")
        
        # Print speaker stats
        print("\n   📊 Speaker Statistics:")
        for speaker, time in speaker_times.items():
            print(f"      {speaker}: {time:.1f} seconds")
    
    # Print preview
    print("\n   📄 Transcript Preview:")
    print("   " + "-" * 56)
    preview_lines = conversation.split("\n")[:5]
    for line in preview_lines:
        print(f"   {line}")
    if len(conversation.split("\n")) > 5:
        print(f"   ... ({len(conversation.split('\n')) - 5} more lines)")
    print("   " + "-" * 56)

except Exception as e:
    print(f"❌ Error parsing transcription: {e}")
    exit(1)

# ============================================
# STEP 3: Analyze with LLM
# ============================================
print("\n🤖 Step 3: Analyzing with Sarvam LLM...")

try:
    analysis_prompt = f"""
Analyze this call transcription and provide insights:

TRANSCRIPTION:
{conversation}

Please answer:
1. Who is the customer and who is the agent?
2. What is the main issue or query?
3. Was the issue resolved?
4. What is the customer sentiment? (Positive/Negative/Neutral)
5. Any key insights or action items?

Provide a concise analysis.
"""
    
    print("   Sending to LLM...")
    messages = [
        {"role": "system", "content": "You are a call analytics expert. Provide clear, structured insights."},
        {"role": "user", "content": analysis_prompt},
    ]
    
    response = client.chat.completions(messages=messages)
    analysis = response.choices[0].message.content
    
    # Save analysis
    analysis_file = Path(OUTPUT_DIR) / "analysis.txt"
    with open(analysis_file, "w", encoding="utf-8") as f:
        f.write(analysis)
    
    print(f"   ✅ Analysis saved to: {analysis_file}")
    
    # Print analysis
    print("\n   📊 ANALYSIS RESULTS:")
    print("   " + "=" * 56)
    for line in analysis.split("\n"):
        print(f"   {line}")
    print("   " + "=" * 56)

except Exception as e:
    print(f"❌ Error during LLM analysis: {e}")
    exit(1)

# ============================================
# SUMMARY
# ============================================
print("\n" + "=" * 60)
print("✅ TEST COMPLETE!")
print("=" * 60)
print(f"\n📁 All outputs saved in: {OUTPUT_DIR}/")
print("   - Transcription JSON")
print("   - conversation.txt (speaker-wise)")
print("   - analysis.txt (LLM insights)")
print("\n🎯 Next Steps:")
print("   1. Review the analysis results above")
print("   2. Try with different audio files")
print("   3. Modify the analysis prompt for custom insights")
print("   4. Ready to build the full dashboard? Let's go!")
print("=" * 60)
