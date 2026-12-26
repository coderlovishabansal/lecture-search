# Lecture Search 🎙️

**Turn recorded lectures into searchable knowledge.**

Lecture Search is an AI-powered lecture processing application that converts recorded lectures into text transcripts, concise summaries, and actionable tasks. It helps users revisit important discussions, find relevant information, and keep track of tasks mentioned during meetings or lectures.

## ✨ Features

- **Audio Transcription:** Convert audio and video recordings into text using Faster-Whisper.
- **Lecture Summarization:** Generate concise summaries using extractive text summarization.
- **AI-Powered Task Extraction:** Identify actionable tasks, their owners, and deadlines using an optional Claude API integration.
- **Rule-Based Fallback:** Automatically use rule-based task extraction when the LLM API is unavailable.
- **Meeting Management:** Create accounts, log in, and access previously processed lectures.
- **Task Management:** View extracted tasks, update owners and deadlines, and mark tasks as completed.
- **CSV Export:** Export extracted tasks for further analysis.
- **Recording Support:** Process recordings from supported public HTTPS links, including YouTube.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API development |
| Faster-Whisper | Speech-to-text transcription |
| SQLite | Database management |
| Claude API | Optional AI-based task extraction |
| JavaScript, HTML, CSS | Frontend |
| yt-dlp | YouTube media downloading |

## 🏗️ Project Architecture

```text
                 Lecture Search
                       |
             Recording URL Input
                       |
                 FastAPI Backend
                       |
                Fetch Recording
                       |
                Faster-Whisper
                       |
              Transcript Generation
                       |
              +--------+--------+
              |                 |
        Task Extraction     Summarization
              |                 |
       +------+-------+         |
       |              |         |
    Claude API    Rule-Based    |
       |           Fallback     |
       +------+-------+---------+
                       |
                SQLite Database
                       |
                Frontend Dashboard
                       |
          Search | Tasks | CSV Export
```

## 📁 Project Structure

```text
Lecture-Search/
│
├── main.py
├── extract.py
├── fetch.py
├── llm.py
├── summary.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── static/
│   └── index.html
│
├── tests/
│   └── test_extract.py
│
├── uploads/       # Created automatically
└── app.db         # Created automatically
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/coderlovishabansal/lecture-search.git
cd lecture-search
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the optional Claude API

Set your Anthropic API key as an environment variable if you want to enable LLM-based task extraction.

PowerShell:

```powershell
$env:ANTHROPIC_API_KEY="your_api_key"
```

Without the API key, the application uses rule-based task extraction.

### 5. Run the application

```bash
python -m uvicorn main:app --reload
```

Open the application at:

http://127.0.0.1:8000

## 🧪 Testing

Run the task extraction tests using:

```bash
python -m pytest tests/
```

## 🔮 Future Improvements

- Semantic search across lecture transcripts.
- Improved task extraction accuracy.
- Speaker identification and diarization.
- Support for more recording formats and languages.
- Advanced filtering and organization of lecture content.

## 👩‍💻 Author

**Lovisha Bansal**

B.Tech – Computer Science and Engineering

GitHub: [@coderlovishabansal](https://github.com/coderlovishabansal)

---

⭐ If you find this project useful, consider giving the repository a star!
---

## 📸 Application Screenshots

### 1. Lecture Search Dashboard

Users can add lecture recordings, select languages, search across lectures, and access their lecture history.

![Lecture Search Dashboard](screenshots/dashboard.jpeg)

### 2. Transcript and Summary

View generated summaries and timestamped transcripts. Search within lectures and navigate to specific moments.

![Transcript and Summary](screenshots/transcript-summary.jpeg)
