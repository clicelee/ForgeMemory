# 🔧 ForgeMemory

> *"The machine breaks. Bob knows how to fix it. Bob is retiring next year. Then what?"*

**ForgeMemory** is an AI-powered knowledge capture platform that transforms Michigan manufacturing workers' decades of tacit expertise into structured, searchable institutional knowledge — before it walks out the door.

Built at **Hack Michigan 2026** · Powered by IBM watsonx + Granite LLM

---

## The Problem

Michigan's skilled trades workforce is aging out faster than it can be replaced:

- **60%** of Michigan's skilled trades workforce is over age 55 *(Michigan Dept. of Labor, 2026)*
- **40–50%** of maintenance & reliability workers will hit retirement age within 5 years *(MaintainX, 2025)*
- **$92B/year** lost in U.S. manufacturing from downtime — 23% caused by human error *(BLS / Korra AI, 2025)*
- **$31.5B/year** lost by Fortune 500 companies due to failed knowledge sharing *(Harvard Business Review)*

The manuals tell you how to run the machine. They don't tell you what Bob does when it makes *that* sound.

---

## The Solution

ForgeMemory gives every factory floor worker a simple interface to capture what they know — voice notes, maintenance logs, repair stories — and uses IBM Granite LLM + RAG to transform that input into:

| Output | Description |
|--------|-------------|
| 🛠 **Troubleshooting Assistant** | Q&A chatbot trained on your plant's real repair history |
| 📋 **Auto-generated SOPs** | Structured standard operating procedures from unstructured notes |
| 🎓 **Onboarding Guides** | New hire training docs generated from veteran expertise |
| 🔊 **Sound Diagnostic Search** | Match machine noises to past incidents to diagnose faults |

---

## The Solution

ForgeMemory gives every factory floor worker a simple interface to capture what they know — voice notes, maintenance logs, repair stories — and uses IBM Granite LLM + RAG to transform that input into institutional knowledge.

**NEW: Multimodal Sound Analysis**
The manuals tell you how to run the machine. They don't tell you what Bob does when it makes *that* sound. Now, ForgeMemory doesn't just listen to Bob's words — it listens to the machine itself. By analyzing the audio features (frequency, timbre, energy) of machine noises, we can match current faults to historical recordings with 90%+ similarity.

---

## Demo Flow

```
Bob (veteran, 58yo)
  └── records voice memo while fixing press machine
      └── "This vibration? Usually bearing wear. Check bolt 3 first..."
      └── [Audio captured: grinding frequency at 4kHz]

ForgeMemory
  └── Whisper STT → text
  └── Librosa → Audio Feature Vector (MFCC, Spectral Centroid)
      └── IBM Granite → structured knowledge entry
          └── stored in Vector DB (Text + Audio Embeddings)

Jay (new hire)
  └── records a weird noise from the machine
  └── asks: "What is this sound?"
      └── Multimodal RAG retrieves Bob's entry based on sound similarity
          └── IBM Granite answers: "That sound matches Bob's 2024 bearing failure (87% similarity).
               Likely cause: bearing wear.
               Steps: 1. Check bolt 3, 2. Inspect bearing housing..."
```

---

## Tech Stack

```
Frontend          React + Tailwind CSS + Shadcn/UI
Backend           Python + FastAPI
AI Core           IBM watsonx.ai + Granite LLM
RAG Pipeline      LangChain + ChromaDB (Multimodal)
Speech-to-Text    OpenAI Whisper (local)
Audio Analysis    Librosa (MFCC, Spectral Centroid)
Database          PostgreSQL (metadata) + ChromaDB (vectors)
Deployment        Docker Compose + IBM Cloud
```

---

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- IBM watsonx API key ([get one here](https://www.ibm.com/watsonx))

### 1. Clone & Configure

```bash
git clone https://github.com/your-team/forgememory.git
cd forgememory
cp .env.example .env
# Fill in your API keys in .env
```

### 2. Start with Docker (Recommended)

```bash
docker-compose up --build
```

App will be available at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### 3. Manual Setup (Development)

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

---

## Project Structure

```
forgememory/
├── frontend/          # React app
├── backend/           # FastAPI server
├── ai/                # AI pipeline modules
├── docs/              # Documentation
├── docker-compose.yml
├── .env.example
└── README.md
```

→ See [`docs/PROJECT_STRUCTURE.md`](docs/PROJECT_STRUCTURE.md) for full breakdown.

---

## Team

Built at Hack Michigan 2026 — TechTown Detroit, May 15–17

| Role | Responsibility |
|------|----------------|
| 🎨 Designer | UI/UX, Figma, slide deck |
| ⚛️ Frontend | React app, chat UI, dashboard |
| 🐍 Backend | FastAPI, file handling, deployment |
| 🤖 AI/ML | Granite integration, RAG pipeline, Whisper STT |
| 📋 PM | Story, demo script, submission |

---

## Judging Criteria Alignment

| Criterion | Our Approach |
|-----------|-------------|
| **Completeness** | Full end-to-end demo: voice in → structured knowledge out → Q&A |
| **Creativity** | Knowledge *preservation*, not another chatbot |
| **Design** | Field-usable UI — works on a tablet on the factory floor |
| **Effectiveness** | Measurable: onboarding time ↓, repeat failure rate ↓ |
| **Michigan Impact** | Built for Michigan's #1 industry, by Michigan builders |

---

## License

MIT License — see [LICENSE](LICENSE)

---

> *"Michigan has the workers. Michigan has the machines. But when the worker leaves, the knowledge leaves too. ForgeMemory makes sure it doesn't."*
