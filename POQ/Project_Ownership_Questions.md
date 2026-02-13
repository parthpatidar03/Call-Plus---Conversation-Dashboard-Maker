# Project Ownership Questions (POQ) - Sarvam Call Pulse

## 1. APPLICATION FLOW
1.  **User Login**: The user logs into the web dashboard.
2.  **Dashboard View**: They see a list of recent call transcriptions and their sentiment scores.
3.  **Upload Audio**: User clicks "New Analysis", uploads an audio file (MP3/WAV).
4.  **Processing**: Ideally, the backend splits the audio (if long) and sends it to Sarvam AI.
5.  **Transcription**: Sarvam AI processes the audio, converting speech to text with speaker labels (Diarization).
6.  **Analysis**: The text is sent to Sarvam's LLM with a specific prompt to extract insights (sentiment, intent, resolution).
7.  **Result Display**: The user sees the completed analysis on the dashboard. They can click to view the full transcript and extracted data.

## 2. SYSTEM ARCHITECTURE
-   **Frontend**: Next.js (React) - User Interface for uploading and viewing data.
-   **Backend**: FastAPI (Python) - API that manages uploads, communicates with Sarvam, and stores results.
-   **Database**: MongoDB - Stores call metadata, transcripts, and analysis results.
-   **AI Engine**: Sarvam AI API - Provides Speech-to-Text and LLM analysis.

## 3. DATA FLOW & TYPES
-   **Audio Files**: Binary data uploaded by user -> stored temporarily on server -> sent to Sarvam.
-   **Transcription**: JSON response from Sarvam containing text segments with timestamps and speaker IDs.
-   **Analysis**: JSON object extracted from LLM response (Sentiment: Positive/Negative, Summary: String).
-   **Database**: JSON documents storing all the above.

## 4. CORE BUSINESS LOGIC
-   **Diarization**: Distinguishing between "Agent" and "Customer" is crucial for meaningful analytics.
-   **Rate Limiting**: Ensuring one user doesn't exhaust the API quota.
-   **Contextual Analysis**: Using the *right* prompt to get useful business insights (churn risk, upsell opportunity) rather than just a summary.

## 5. EXTERNAL DEPENDENCIES
-   **Sarvam AI API**: Critical for STT and LLM. Failure means no core functionality.
-   **MongoDB**: Data persistence.

## 6. ERROR SOURCES
-   **Upload Failures**: Network issues or unsupported file formats.
-   **API Errors**: Sarvam API down or rate limit exceeded.
-   **Parsing Errors**: LLM output not matching expected JSON format.

## 7. ONE DEEP OWNERSHIP AREA (Focus: Backend Integration)
-   **Integration Logic**: How we handle long audio files (splitting), error retries, and asynchronous processing (polling for results) is the "glue" that makes this a robust application.

## 8. ASSUMPTIONS & CONSTRAINTS
-   **Audio Quality**: Assumes reasonably clear audio for accurate transcription.
-   **Language**: Assumes support for languages covered by Sarvam (English + Indian languages).
-   **API Costs**: Assumes API usage is within budget/quota.

## 9. BASIC SECURITY
-   **API Key Protection**: Server-side only storage of Sarvam keys.
-   **Input Validation**: Checking file types and sizes before processing.

## 10. SIMPLIFICATIONS
-   **Auth**: Simple local auth or mock auth for the MVP to focus on AI features.
-   **Storage**: Local file storage for audio instead of S3 for simplicity.
