# Quick Test Script Explanation

## What is `quick_test.py`?

This is a **30-minute validation script** that tests Sarvam AI's core features without building a full application.

---

## What the Code Does (Step-by-Step)

### **Step 1: Upload Audio File**
```python
job = client.speech_to_text_translate_job.create_job(
    model="saaras:v3",
    mode="translate",
    with_diarization=True,
)
```

**What happens:**
- Creates a "job" on Sarvam's servers
- `mode="translate"`: If audio is in Hindi/Tamil, it translates to English
- `with_diarization=True`: Identifies different speakers (Agent vs Customer)

**Why this exists:**
- Without this, you'd just get plain text with no speaker labels
- Diarization is crucial for call analytics (who said what?)

**What breaks if removed:**
- You won't know if the agent or customer said something
- Can't analyze agent performance

---

### **Step 2: Wait for Processing**
```python
job.wait_until_complete()
```

**What happens:**
- The script pauses and checks every few seconds if Sarvam finished processing
- This is called "polling"

**Why this exists:**
- Audio processing takes time (30 seconds to 3 minutes)
- We can't proceed without the transcript

**What breaks if removed:**
- Script would try to read results before they're ready → Error

---

### **Step 3: Parse Transcription**
```python
for entry in diarized:
    speaker = entry["speaker_id"]
    text = entry["transcript"]
    lines.append(f"{speaker}: {text}")
```

**What happens:**
- Reads the JSON response from Sarvam
- Extracts each line of dialogue
- Formats it as: `SPEAKER_00: Hello, how can I help?`

**Why this exists:**
- Raw JSON is hard to read
- We need clean text for the LLM to analyze

**What breaks if removed:**
- You'd see messy JSON instead of readable conversation
- LLM analysis would be less accurate

---

### **Step 4: Calculate Speaking Time**
```python
duration = end - start
speaker_times[speaker] = speaker_times.get(speaker, 0.0) + duration
```

**What happens:**
- For each speaker, adds up total seconds they spoke
- Example: `SPEAKER_00: 45.3 seconds, SPEAKER_01: 32.1 seconds`

**Why this exists:**
- In call centers, agents should listen more than they talk
- If agent talks 80% of the time, that's a red flag

**What breaks if removed:**
- You lose valuable analytics (talk-time ratio)

---

### **Step 5: LLM Analysis**
```python
response = client.chat.completions(messages=messages)
analysis = response.choices[0].message.content
```

**What happens:**
- Sends the transcript to Sarvam's LLM (like ChatGPT)
- Asks specific questions: "Who is the customer? What's the issue?"
- LLM reads the conversation and answers

**Why this exists:**
- Humans can't manually review 1000s of calls
- AI extracts key insights automatically

**What breaks if removed:**
- You'd have transcripts but no insights
- Still need to read everything manually

---

## Why This Structure?

### **Why separate steps instead of one big function?**
- **Debugging**: If Step 2 fails, you know it's the transcription, not the analysis
- **Reusability**: Later, you can reuse Step 5 (LLM) for other tasks
- **Learning**: You see each API call clearly

### **Why save to files instead of just printing?**
- **Proof of work**: You can show the outputs later
- **Debugging**: If something looks wrong, you can check the saved JSON
- **Reuse**: You can re-analyze the same transcript without re-uploading audio

---

## Common Errors & What They Mean

### **"Audio file not found"**
```python
if not os.path.exists(AUDIO_FILE):
    print("❌ Error: Audio file not found!")
```
**Why this check exists:**
- If the file path is wrong, the script would crash with a confusing error
- This gives you a clear message

### **"Transcription failed"**
```python
if job.is_failed():
    print("❌ Transcription failed!")
```
**Possible reasons:**
- Audio file is corrupted
- File is too long (>1 hour)
- Sarvam API is down
- Your API quota is exhausted

---

## Interview-Ready Explanation

**Interviewer:** "Explain this script like you wrote it."

**You:** 
> "This script tests Sarvam AI's Speech-to-Text and LLM APIs. First, it uploads an audio file and creates a transcription job with diarization enabled, which identifies different speakers. Then it polls the API until processing completes—this is necessary because audio transcription isn't instant. Once done, it parses the JSON response into a readable format and calculates speaking time per speaker, which is useful for call center analytics. Finally, it sends the transcript to Sarvam's LLM with a custom prompt to extract insights like customer sentiment and issue resolution. All outputs are saved to files for review. The modular structure makes it easy to debug and reuse components later in the full application."

---

## Next Steps After This Works

1. **Try different prompts** in Step 5 (e.g., "Detect angry customers")
2. **Test with Hindi audio** to see translation in action
3. **Build the FastAPI backend** to handle uploads from a web UI
4. **Add MongoDB** to store results permanently

---

**Questions to test your understanding:**

1. Why do we need `with_diarization=True`?
2. What happens if you remove `job.wait_until_complete()`?
3. Why calculate speaking time per speaker?
4. What's the difference between transcription and analysis?

*(Answers are in the sections above!)*
