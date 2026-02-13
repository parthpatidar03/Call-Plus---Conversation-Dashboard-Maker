# Call Pulse 📞

> AI-Powered Call Analytics Dashboard built with Sarvam AI

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Call Pulse is a full-stack AI-powered call analytics platform that provides real-time transcription with speaker diarization and sentiment analysis for customer service calls in multiple Indian languages.

![Call Pulse Demo](docs/screenshots/demo.png)

## ✨ Features

- 🎙️ **Multilingual Speech-to-Text** - Supports 10+ Indian languages using Sarvam AI
- 👥 **Speaker Diarization** - Automatically identifies customer vs agent
- 🤖 **AI-Powered Analysis** - Sentiment detection, issue resolution tracking
- ⚡ **Real-time Progress** - Live updates during transcription
- 🎨 **Modern UI** - Sarvam-inspired design with glassmorphism effects
- 🔒 **Secure** - Environment-based API key management

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Sarvam AI API Key ([Get it here](https://dashboard.sarvam.ai))

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/call-pulse.git
   cd call-pulse
   ```

2. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your Sarvam API key
   ```

3. **Install dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   # Start backend
   python main.py
   
   # Open frontend (in another terminal/window)
   # Simply double-click frontend/index.html
   ```

5. **Upload and analyze!**
   - Upload an audio file (MP3/WAV/M4A)
   - Wait for AI processing (1-3 minutes)
   - View detailed analysis with transcript and insights

## 📁 Project Structure

```
call-pulse/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── requirements.txt     # Python dependencies
│   ├── uploads/             # Uploaded audio files
│   └── outputs/             # Transcription results
├── frontend/
│   ├── index.html           # Main UI
│   ├── styles.css           # Styling
│   └── script.js            # API integration
├── POQ/                     # Project documentation
│   ├── Project_Ownership_Questions.md
│   ├── Backend_Integration_Explanation.md
│   └── REST_vs_Batch_API.md
├── .env.example             # Environment template
├── .gitignore
└── README.md
```

## 🎯 How It Works

1. **User uploads audio** → Frontend validates and sends to backend
2. **Backend processes** → Uploads to Sarvam AI for transcription
3. **Sarvam AI transcribes** → Returns speaker-wise transcript
4. **AI analyzes** → LLM extracts insights (sentiment, resolution)
5. **Results displayed** → Modal shows transcript + analysis

## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| **Backend** | FastAPI (Python) |
| **Frontend** | HTML/CSS/JavaScript |
| **AI/ML** | Sarvam AI (STT + LLM) |
| **Async Processing** | FastAPI BackgroundTasks |
| **Design** | Glassmorphism, Gradient Backgrounds |

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/upload` | POST | Upload audio file |
| `/status/{job_id}` | GET | Get job status |
| `/results/{job_id}` | GET | Get analysis results |
| `/jobs` | GET | List all jobs |

## 🎨 Design Features

- Teal-Indigo-Purple gradient backgrounds
- Glassmorphism cards with backdrop blur
- Indian-inspired SVG decorative elements
- Morphing blob animations
- Real-time progress indicators

## 📖 Documentation

- [Setup Guide](RUN.md) - Detailed installation steps
- [Backend Explanation](POQ/Backend_Integration_Explanation.md) - Code walkthrough
- [Design Breakdown](POQ/Frontend_Design_Explanation.md) - UI/UX details
- [API Documentation](CHECKLIST.md) - Testing & troubleshooting

## 🐛 Troubleshooting

**Backend offline?**
```bash
cd backend
python main.py
```

**API key error?**
- Check `.env` file exists
- Verify `SARVAM_API_KEY=sk_...` is set

**Upload fails?**
- File must be < 100MB
- Format: MP3, WAV, or M4A only

See [CHECKLIST.md](CHECKLIST.md) for detailed troubleshooting.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.


## 🙏 Acknowledgments

- [Sarvam AI](https://sarvam.ai) for the amazing AI APIs
- Inspired by Sarvam's beautiful UI design

## 📧 Contact

Have questions? Reach out at your.email@example.com

---

**⭐ If you find this project useful, please give it a star!**
