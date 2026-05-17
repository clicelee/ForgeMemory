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

ForgeMemory gives every factory floor worker a simple interface to capture what they know — voice notes, maintenance logs, repair stories — and uses IBM Granite LLM + RAG to transform that input into institutional knowledge.
The manuals tell you how to run the machine. They don't tell you what Bob does when it makes *that* sound. Now, ForgeMemory doesn't just listen to Bob's words — it listens to the machine itself. By analyzing the audio features (frequency, timbre, energy) of machine noises, we can match current faults to historical recordings with 90%+ similarity.

| Output | Description |
|--------|-------------|
| 🛠 **Troubleshooting Assistant** | Q&A chatbot trained on your plant's real repair history |
| 📋 **Auto-generated SOPs** | Structured standard operating procedures from unstructured notes |
| 🎓 **Onboarding Guides** | New hire training docs generated from veteran expertise |
| 🔊 **Sound Diagnostic Search** | Match machine noises to past incidents to diagnose faults |

---

## Architecture

<img width="839" height="448" alt="Screenshot 2026-05-16 at 9 20 45 PM" src="https://github.com/user-attachments/assets/161ec78d-94d6-4bd8-be45-6a2e75a69f55" />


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

## Technical Deep Dive

### 1. Multimodal Acoustic RAG
Unlike standard RAG systems that only store text embeddings, our architecture utilizes dual collections in ChromaDB. One stores standard Granite text embeddings, and the other stores proprietary **Acoustic Feature Vectors**. When a machine noise is captured, we bypass generic audio-to-text models. Instead, we use `Librosa` to perform rigorous signal processing, extracting Mel-frequency cepstral coefficients (MFCCs) for waveform shape, Spectral Centroids for pitch/timbre, and RMS Energy for volume variations. These are concatenated into a flattened mathematical signature of the machine's failure state.

### 2. Intelligent Data Structuring via watsonx.ai
When a messy voice transcript (parsed locally via OpenAI Whisper) is ingested, the system passes this unstructured text to the `ibm/granite-8b-code-instruct` model via the **watsonx.ai API**. Using a strict extraction prompt, Granite intelligently parses the colloquial shop-floor language and outputs a perfectly formatted JSON object. This auto-categorizes the issue, isolates symptoms, and generates a step-by-step Standard Operating Procedure (SOP), transforming a passing human thought into a permanent digital asset.

### 3. Cross-Modal Retrieval
During a query, if a user uploads a machine noise, the system queries the acoustic vector database first. It retrieves the rich text metadata linked to that specific sound signature, appends it to the user's prompt context, and allows the Granite LLM to synthetically reason out the solution. It’s not keyword matching; it is true mathematical pattern recognition.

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
├── docker-compose.yml
├── .env.example
└── README.md
```


---

> *"Michigan has the workers. Michigan has the machines. But when the worker leaves, the knowledge leaves too. ForgeMemory makes sure it doesn't."*
