# 🎯 AI Interview Copilot Pro
> **Professional Adaptive AI Interview Coach with Real-Time Answer Feedback, Voice Walkie-Talkie Mode, Dynamic Difficulty & Gap-Year Coaching**

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Powered by Gemini](https://img.shields.io/badge/AI-Google%20Gemini%203.1%20Flash-orange.svg)](https://aistudio.google.com)

---

## 📌 Overview

**AI Interview Copilot Pro** is a **Professional Adaptive AI Interview Coach** designed specifically for students, fresh graduates, first-time interview candidates, and professionals who feel nervous or unprepared for technical and behavioral interviews.

Unlike static 5-question quiz platforms, AI Interview Copilot Pro functions as an **interactive, intelligent interviewer and coach**:
1. **Dynamic Questioning (No Fixed Limits)**: Questions adapt turn-by-turn based on candidate resume, target role, performance, topics covered, and difficulty level. Choose from *Quick Practice (5 Qs)*, *15-minute*, *30-minute*, *45-minute*, or *Unlimited Practice*.
2. **Real-Time Answer Coaching**: Every answer is immediately analyzed for technical depth, completeness, relevance, communication clarity, and STAR structure, with concise feedback on *what was good*, *what was missing*, and *how to structure a winning answer*.
3. **Try Again (Retry Answer)**: Candidates can immediately retry the same question with coaching guidance. The AI stores both attempts, compares Attempt 1 vs Attempt 2, and celebrates measured improvement!
4. **Intelligent Follow-Up Questions**: The interviewer listens conversationally, digging into specific architectural choices (*"Why PostgreSQL over MongoDB?"*, *"How did you handle auth in that REST API?"*).
5. **No-Penalty "New Question"**: Unfamiliar with a question? Click **New Question** to pivot to an alternative scenario testing the same competency without hurting your score.
6. **Adaptive Difficulty**: Dynamically scales across **Beginner**, **Intermediate**, and **Advanced** based on performance.
7. **Enhanced Walkie-Talkie Voice Channel**: Built-in animated waveform audio visualizer, AI Text-to-Speech (TTS), Push-to-Talk Speech Recognition (STT), radio chirp sound effects, and text input fallback.
8. **Grace Years & Gap Coaching**: Specialized coaching to help candidates explain graduation delays, career pivots, and gap years with undeniable confidence and positive framing.
9. **Comprehensive Executive PDF Reports**: Detailed scorecard across 7 core competencies, question-by-question reviews with senior engineer model answers, most improved answer spotlight, and personalized next-step practice plans.

---

## 🚀 Interview Tracks & Modes

| Mode | Focus Area |
| :--- | :--- |
| **Mixed Interview** | Balanced real-world technical, behavioral, and architectural progression. |
| **Technical Mastery** | Deep technical principles, system architecture, data structures, and algorithms. |
| **HR / Behavioral** | Behavioral scenarios, STAR method alignment, communication, and teamwork. |
| **Project Deep Dive** | Architecture trade-offs, scalability constraints, personal contribution, and debugging. |
| **Resume Deep Dive** | Rigorous verification of technologies, projects, and claims listed on the resume. |
| **Practice / Learning Mode** | High-coaching mode with expanded hints and educational breakdowns. |
| **Pressure Interview** | Fast-paced, challenging edge cases and ambiguous constraints for advanced candidates. |

---

## 🏗️ Adaptive Engine Architecture

```mermaid
flowchart TD
    A[Candidate Uploads Resume PDF/TXT] --> B[Resume Profiler & Entity Parser]
    B --> C[Adaptive Session Context Initialized]
    
    subgraph Adaptive Live Interview Loop
        C --> D[Adaptive Question Generator]
        D --> E[Walkie-Talkie Voice TTS Speaks Question]
        E --> F[Candidate Speaks via Push-to-Talk STT]
        F --> G[Real-Time Answer Evaluation]
        G --> H[Coaching Feedback Displayed]
        H -->|Try Again| I[Candidate Re-answers Question]
        I --> J[Attempt 1 vs Attempt 2 Comparison]
        J --> H
        H -->|New Question| K[Alternative Question on Same Skill]
        K --> D
        H -->|Next Question| L[Intelligent Follow-up / Skill Progression]
        L --> D
    end
    
    D -->|Session Complete or Manual End| M[Executive Evaluator]
    M --> N[Overall Readiness Score 0-100]
    M --> O[7 Core Competency Breakdown]
    M --> P[Most Improved Answer Spotlight]
    M --> Q[Questions Struggled With & Next Steps Plan]
    M --> R[Downloadable PDF Performance Report]
    M --> S[SQLite Database & Historical Analytics]
```

---

## 🛠️ Tech Stack

- **Frontend Framework**: [Streamlit](https://streamlit.io/)
- **LLM Integrations**: Google Gemini (`google-genai` 3.1-flash-lite / 3.8-flash), OpenAI (`openai`), Groq
- **Audio & Voice**: HTML5 Web Speech API (`SpeechRecognition` & `SpeechSynthesis`) + Web Audio API
- **Document Parsing**: `PyPDF2`
- **PDF Generation**: `reportlab`
- **Database & Persistence**: SQLite3
- **Data Analytics**: `pandas`

---

## ⚡ Quick Start

### 1. Clone & Set Up Virtual Environment
```powershell
git clone https://github.com/nakul-bidhuri/Ai_interview_copilot.git
cd Ai_interview_copilot

python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API Key (Optional)
Add your Gemini API key to `.env`:
```env
GEMINI_API_KEY="your-gemini-api-key-here"
```
*(The app also runs automatically on its built-in **Intelligent Offline Simulator** if no key is entered!)*

### 3. Run the Streamlit Application
```powershell
streamlit run app.py
```
Open **`http://localhost:8501`** in your browser.

---

## 📄 License
This project is open-source under the MIT License.
