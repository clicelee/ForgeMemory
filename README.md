# 🔧 ForgeMemory

> *"The machine breaks. Bob knows how to fix it. Bob is retiring next year. Then what?"*

**ForgeMemory** is an AI-powered knowledge capture platform that transforms Michigan manufacturing workers' decades of tacit expertise into structured, searchable institutional knowledge — before it walks out the door.

Built at **Hack Michigan 2026** · Powered by IBM watsonx + Granite LLM

---

## The Problem

Michigan is facing a critical "Tribal Knowledge Crisis" as its skilled workforce retires:

- **Growing Shortage**: Michigan has a growing skilled trades shortage, and official state materials say the shortage is expected to continue through 2030.
- **Retirement Wave**: MaintainX reported that **40–50%** of the maintenance and reliability workforce will reach retirement age within five years.
- **Financial Impact**: Harvard Business Review reported that Fortune 500 companies lose a combined **$31.5 billion per year** from employees failing to share knowledge.
- **Efficiency Loss**: New hires often take months to reach full productivity because the "implicit" and "tacit" knowledge of veterans is never documented.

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

## System Architecture

### Overview

```text
┌─────────────────────────────────────────────────────┐
│                   FRONTEND (React)                  │
│  Capture Page │ Assistant Page │ Knowledge Page     │
│  (NEW: Voice Visualizer & Multimodal Chat)          │
└──────────────────────┬──────────────────────────────┘
                       │ REST API (JSON + Multipart)
┌──────────────────────▼──────────────────────────────┐
│                  BACKEND (FastAPI)                  │
│   /ingest    │    /query/multimodal    │    /knowledge
│                                                     │
│   file_service ──► ai_service ──► storage_service   │
└──────────────────────┬──────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        ▼              ▼              ▼
┌──────────────┐ ┌──────────┐ ┌────────────┐
│ IBM watsonx  │ │ ChromaDB │ │ PostgreSQL │
│ Granite LLM  │ │ Vector   │ │ Metadata   │
└──────────────┘ └──────────┘ └────────────┘
```

### 1. Knowledge Ingest Pipeline

```text
User Input
    │
    ├── [Voice] ──┬──► Whisper STT ───────► Text Transformation
    │             └──► Librosa Features ──► Audio Feature Vector (MFCC, etc.)
    ├── [Text] ───────────────────────────► Direct Passing
    └── [File] ──► Parser (PDF/CSV) ──────► Text Extraction
                        │
                        ▼
              Text Chunking (512 tokens)
                        │
                        ▼
              IBM Granite LLM
                        │
                        ▼
              Structured JSON Output
                        │
                 ┌──────┴──────┐
                 ▼             ▼
           ChromaDB       PostgreSQL
         (Text + Audio)   (Metadata)
```

### 2. Multimodal RAG Query Pipeline

```text
User Query: "Press machine making grinding noise" + [Recorded Sound]
    │
    ▼
1. Query Embedding (Text)
2. Audio Feature Extraction (Sound)
    │
    ▼
ChromaDB Multimodal Search
    │
    ▼
Context Assembly
    │
    ▼
IBM Granite LLM Reasoning
    │
    ▼
Structured Response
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
git clone https://github.com/clicelee/ForgeMemory.git
cd ForgeMemory
cp .env.example .env
# Fill in your API keys in .env
```

### 2. Start with Docker (Recommended)

```bash
docker compose up --build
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
uvicorn main:app --reload --port 8000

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

---

## Judging Criteria Alignment

| Criterion | My Approach |
|-----------|-------------|
| **Completeness** | Full end-to-end demo: voice in → structured knowledge out → Q&A |
| **Creativity** | Knowledge *preservation*, not another chatbot |
| **Design** | Field-usable UI — works on a tablet on the factory floor |
| **Effectiveness** | Measurable: onboarding time ↓, repeat failure rate ↓ |
| **Michigan Impact** | Built for Michigan's #1 industry, by a Michigan builder |

---

## License

MIT License — see [LICENSE](LICENSE)

---

> *"Michigan has the workers. Michigan has the machines. But when the worker leaves, the knowledge leaves too. ForgeMemory makes sure it doesn't."*
