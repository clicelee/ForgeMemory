# ForgeMemory

> *"The machine breaks. Bob knows how to fix it. Bob is retiring next year. Then what?"*

ForgeMemory is a knowledge capture platform for manufacturing floors. It records what veteran technicians know — voice notes, repair stories, and the machine sounds themselves — and turns it into a structured, searchable knowledge base that outlives any single employee.

Built at Hack Michigan 2026 on IBM watsonx.

---

## The Problem

Michigan's skilled trades workforce is aging out faster than it can be replaced:

- **60%** of Michigan's skilled trades workforce is over age 55 *(Michigan Dept. of Labor, 2026)*
- **40–50%** of maintenance and reliability workers reach retirement age within 5 years *(MaintainX, 2025)*
- **$92B/year** lost in U.S. manufacturing to downtime, 23% of it caused by human error *(BLS / Korra AI, 2025)*
- **$31.5B/year** lost by Fortune 500 companies to failed knowledge sharing *(Harvard Business Review)*

Manuals document how to run a machine. They don't document what a 30-year veteran does when it makes *that* sound.

---

## The Solution

ForgeMemory gives every floor worker a simple interface to capture what they know, and it listens to more than words: machine noises are fingerprinted and indexed alongside the text, so a fault can be diagnosed by the sound it makes.

| Feature | Description |
|---------|-------------|
| **Knowledge Capture** | Record a voice note, upload a document, or type a quick entry from the shop floor. Speech is transcribed locally with Whisper. |
| **Acoustic Diagnosis** | Machine sounds are converted to acoustic signatures and matched against past incident recordings. |
| **Troubleshooting Assistant** | A RAG chatbot grounded in the plant's own repair history. Answers follow a diagnosis → recommended action → safety format. |
| **Knowledge Library** | A searchable, categorized archive of every entry, with playback of the original recordings. |

---

## Architecture

<img width="839" height="448" alt="Screenshot 2026-05-16 at 9 20 45 PM" src="https://github.com/user-attachments/assets/161ec78d-94d6-4bd8-be45-6a2e75a69f55" />

---

## How It Works

```
Bob (veteran, 30 years on the floor)
  └── records a voice memo while fixing the press machine
      "This vibration? Usually bearing wear. Check bolt 3 first..."
      [machine noise captured alongside the note]

ForgeMemory
  └── Whisper (local) → transcript
  └── librosa → acoustic signature (MFCC, spectral centroid, RMS energy)
  └── Granite embeddings → ChromaDB (separate text and audio collections)

Jay (new hire)
  └── records the same grinding noise months later
  └── asks: "What is this sound?"
      └── acoustic match retrieves Bob's entry; semantic search adds related context
      └── Granite answers from that context:
          Diagnosis: matches a recorded bearing-wear incident on this press
          Recommended Action: check bolt 3, then inspect the bearing housing
          Safety: lock out the machine before opening the housing
```

---

## Tech Stack

```
Frontend         React 18 + TypeScript + Vite + Tailwind CSS
Backend          FastAPI + SQLAlchemy + PostgreSQL
LLM              IBM watsonx.ai — ibm/granite-8b-code-instruct
Embeddings       IBM watsonx.ai — ibm/granite-embedding-278m-multilingual
Vector Store     ChromaDB (text and acoustic collections)
Speech-to-Text   OpenAI Whisper, run locally
Audio Analysis   librosa (MFCC, spectral centroid, RMS energy)
Deployment       Docker Compose
```

---

## Technical Deep Dive

### Acoustic fingerprinting

Machine noise is treated as a signal, not as speech. librosa extracts 13 Mel-frequency cepstral coefficients (waveform shape), the spectral centroid (timbre) and RMS energy (volume), each averaged over time and concatenated into a compact acoustic signature. Signatures are stored in a dedicated ChromaDB collection with cosine distance, so "what does this sound like?" becomes a nearest-neighbor query over past incidents.

### Ingestion pipeline

Voice notes are transcribed by a local Whisper model — only text leaves the server, for embedding. Transcripts and documents are chunked (512 characters with 64 overlap), embedded with Granite, and stored in the text collection. When a machine recording accompanies an entry, its acoustic signature is stored with the full fix description attached as metadata.

### Cross-modal retrieval

An audio query searches the acoustic collection first, and the repair text attached to the closest matches is pulled into the context. A semantic search over the text collection runs alongside it. Granite then generates the answer from that combined context under a strict prompt that enforces the diagnosis / action / safety structure and refuses to answer beyond what the knowledge base actually contains.

### Demo mode

Set `DEMO_MODE=true` to run the full stack without watsonx credentials; generation and embeddings return stubbed values so the app flow can be tested end to end.

---

## Quick Start

### Prerequisites

- Docker & Docker Compose
- IBM watsonx API key ([ibm.com/watsonx](https://www.ibm.com/watsonx)) — or `DEMO_MODE=true`
- For manual setup: Python 3.10+, Node.js 18+

### 1. Clone and configure

```bash
git clone https://github.com/clicelee/ForgeMemory.git
cd ForgeMemory
cp .env.example .env
# fill in your watsonx credentials
```

### 2. Run with Docker (recommended)

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

### 3. Manual setup (development)

Start PostgreSQL and ChromaDB first (easiest via `docker compose up postgres chromadb`), then:

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt -r ../ai/requirements.txt
PYTHONPATH=.. uvicorn main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
VITE_API_URL=http://localhost:8000/api/v1 npm run dev
```

---

## Project Structure

```
ForgeMemory/
├── frontend/                # React + Vite app
│   └── src/
│       ├── pages/           # Home, Capture, Assistant, Knowledge
│       ├── components/      # Navbar, VoiceRecorder, ...
│       └── lib/             # API client and shared types
├── backend/                 # FastAPI server
│   └── app/
│       ├── api/             # /ingest, /query, /knowledge, /health
│       ├── services/        # AI service facade, file parsing
│       ├── models/          # SQLAlchemy models, Pydantic schemas
│       └── core/            # Settings, database session
├── ai/                      # Model pipelines, usable standalone
│   ├── pipelines/           # Ingest, RAG, STT
│   ├── utils/               # watsonx client, vector store, audio features
│   └── prompts/             # Prompt templates
├── docker-compose.yml       # frontend + backend + PostgreSQL + ChromaDB
└── .env.example
```

---

## License

MIT — see [LICENSE](LICENSE).
