# Understanding Sarvam AI APIs - REST vs Batch

## 🔍 **Why We Got the `mode` Error**

Looking at the official documentation, Sarvam AI has **TWO different APIs**:

---

## **1. REST API** (`/speech-to-text`)

### **Features:**
- ✅ Fast responses (< 30 seconds)
- ✅ Supports `mode` parameter (`translate`, `transcribe`, `verbatim`, etc.)
- ✅ Immediate results
- ❌ **NO diarization** (speaker identification)

### **Use Case:**
Quick transcriptions where you don't need to know who's speaking.

### **Example:**
```python
client.speech_to_text.transcribe(
    file=audio_file,
    model="saaras:v3",
    mode="translate",  # ✅ Supported here!
)
```

---

## **2. Batch API** (What We're Using)

### **Features:**
- ✅ Handles longer audio files
- ✅ **Supports diarization** (identifies speakers: SPEAKER_00, SPEAKER_01)
- ✅ Asynchronous processing (1-3 minutes)
- ❌ **NO `mode` parameter**

### **Use Case:**
Call analytics where you need to know customer vs agent.

### **Example:**
```python
job = client.speech_to_text_translate_job.create_job(
    model="saaras:v3",
    with_diarization=True,  # ✅ Only available in Batch API
    # mode="translate"  # ❌ NOT SUPPORTED in Batch API
)
```

---

## **Why We're Using Batch API**

For **Call Pulse**, we need:
1. ✅ **Diarization** - to identify customer vs agent
2. ✅ **Speaker times** - to see who spoke more
3. ✅ **Speaker-wise transcript** - for better analysis

**Batch API is the only option that supports diarization.**

---

## **The Translation Confusion**

### **In REST API:**
You specify `mode="translate"` to convert Hindi → English.

### **In Batch API:**
The job type **`speech_to_text_translate_job`** already means it will translate!
- No `mode` parameter needed
- Translation happens automatically for non-English audio

---

## **What If We Want Only Transcription (No Translation)?**

If you want to keep the original language (e.g., Hindi audio → Hindi text), use:
```python
job = client.speech_to_text_job.create_job(  # Changed from translate_job
    model="saaras:v3",
    with_diarization=True,
)
```

Notice: `speech_to_text_job` instead of `speech_to_text_translate_job`

---

## **Current Implementation (Correct)**

```python
# backend/main.py line 177
job = client.speech_to_text_translate_job.create_job(
    model="saaras:v3",
    with_diarization=True,
)
```

**What this does:**
1. Accepts audio in any Indian language or English
2. Transcribes with speaker labels (SPEAKER_00, SPEAKER_01)
3. Translates non-English audio to English automatically
4. Returns speaker-wise transcript

---

## **Pricing Difference**

From the docs:
> "Pricing differs for REST and Batch APIs. Diarization is only available in Batch API with separate pricing."

So we're paying slightly more for:
- Diarization (speaker identification)
- Longer processing time support
- Background job processing

---

## **Interview Question**

**"Why did you choose Batch API over REST API?"**

> "I chose the Batch API because our use case requires speaker diarization to distinguish between customer and agent. The REST API is faster but doesn't support diarization. Since call analytics depends on identifying who said what, diarization was non-negotiable. The Batch API processes asynchronously and returns results with speaker IDs, which we then use for sentiment analysis and performance tracking."

---

## **Summary**

| Feature | REST API | Batch API (Ours) |
|---------|----------|------------------|
| **Speed** | < 30 sec | 1-3 min |
| **Mode parameter** | ✅ Yes | ❌ No |
| **Diarization** | ❌ No | ✅ Yes |
| **Translation** | Via `mode` | Via job type |
| **Best for** | Quick transcription | Call analytics |

---

**Conclusion:** Our fix (removing `mode`) was correct. The Batch API handles translation automatically via the job type name!
