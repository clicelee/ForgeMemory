# ForgeMemory

> *"The machine breaks. Bob knows how to fix it. Bob is retiring next year. Then what?"*

ForgeMemory is an industrial AI decision-support platform. It uses machine sounds to help newer engineers find experienced technicians’ maintenance records while troubleshooting. Engineers make the final maintenance decision. It records what veteran technicians know — voice notes, repair stories, and the machine sounds themselves — and turns it into a structured, searchable knowledge base that outlives any single employee.

Built at Hack Michigan 2026 on IBM watsonx. The hackathon challenged teams to solve problems facing Michigan communities. Our team focused on Michigan manufacturers and the repair knowledge that can leave the shop floor when experienced technicians retire.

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

Floor workers can save a repair note and a machine recording together. An engineer investigating a later incident can retrieve that experience by describing a symptom or uploading a sound.

| Feature | Description |
|---------|-------------|
| **Knowledge Capture** | Record a voice note, upload a document, or type a quick entry from the shop floor. Speech is transcribed locally with Whisper. |
| **Acoustic Incident Search** | Machine sounds are converted to acoustic fingerprints and matched against past incident recordings. |
| **Troubleshooting Assistant** | A RAG chatbot grounded in the plant's own repair history. Answers distinguish recorded incidents from possible causes, suggest inspections and cite source excerpts. |
| **Knowledge Library** | A searchable, categorized archive of every entry, with playback of the original recordings. |

---

## Product demo

**00:48 · ForgeMemory home screen**

![ForgeMemory home screen](documentation/demo/home.gif)

**01:01 · Record machine sound for a maintenance entry**

![Record machine sound for a maintenance entry](documentation/demo/machine-recording.gif)

**01:05 · Save a maintenance entry**

![Save a maintenance entry](documentation/demo/save-entry.gif)

**01:35 · Open a saved record and its audio player**

![Open a saved record and its audio player](documentation/demo/library.gif)

**01:59 · Record a voice message on a phone**

![Record a voice message on a phone](documentation/demo/mobile-voice.gif)

**02:09 · View the question and assistant response on mobile**

![View the question and assistant response on mobile](documentation/demo/assistant.gif)

## Architecture

![Docker Compose services, backend storage and the external watsonx.ai connection](documentation/architecture.png)

Compose runs four services. Vite proxies `/api` and `/static/audio/` to the backend. Inside the backend, Whisper transcribes voice notes and librosa builds acoustic fingerprints. SQLAlchemy writes library and chat records to PostgreSQL. The Chroma HTTP client reads and writes separate text and audio indexes at `chromadb:8000` (host port `8001`). Original recordings live in the bind-mounted `backend/static/audio/` directory. In live mode, the backend sends text to the AI service for embeddings and sends the question and selected excerpts for generation. [Compose configuration](docker-compose.yml) · [Vite proxy](frontend/vite.config.ts) · [Vector collections](ai/utils/vector_store.py)

[Original hackathon architecture image](https://github.com/user-attachments/assets/161ec78d-94d6-4bd8-be45-6a2e75a69f55)

---

## How It Works

![Three steps: capture the incident, find past records and review the evidence](documentation/workflow.png)

```
Bob (veteran, 30 years on the floor)
  └── records a voice memo while fixing the press machine
      "This vibration? Usually bearing wear. Check bolt 3 first..."
      [machine noise captured alongside the note]

ForgeMemory
  └── Whisper (local) → transcript
  └── librosa → acoustic fingerprint (rhythm, impacts, tones)
  └── Granite embeddings → ChromaDB (separate text and audio collections)

Jay (new hire)
  └── hears grinding during a press cycle and uploads a recording
  └── asks which earlier incidents involved this sound
      └── acoustic retrieval finds Bob's note and text search finds related excerpts
      └── the assistant identifies bearing wear as a possibility mentioned by Bob
      └── Jay checks the source, verifies the press and load, and consults its approved SOP
```

---

## Tech Stack

```
Frontend         React 18 + TypeScript + Vite + Tailwind CSS
Backend          FastAPI + SQLAlchemy + PostgreSQL
LLM              IBM Granite — on watsonx.ai, or free on Cloudflare Workers AI (Granite 4.0 Micro)
Embeddings       Granite Embedding on watsonx.ai, or BGE-M3 on Workers AI
Vector Store     ChromaDB (text and acoustic collections)
Speech-to-Text   OpenAI Whisper, run locally
Audio Analysis   librosa (rhythm, impacts and tones per frequency band)
Deployment       Docker Compose
```

---

## Technical Deep Dive

### Acoustic fingerprinting

Machine noise is treated as a signal, not as speech. librosa splits a recording into 40 frequency bands and measures how each one behaves over time: how fast and how strongly it fluctuates, how sharply impacts rise above the usual level, and at which pitches steady tones stand out. Recording volume and silence do not affect the result. A projection fitted on 16 MIMII machines then plays down whatever also changes between recordings of one machine, such as the microphone, the room, background noise and speed. Fingerprints are stored in a dedicated ChromaDB collection with cosine distance, so "what does this sound like?" becomes a nearest-neighbor query over past incidents.

### Ingestion pipeline

Voice notes are transcribed by a local Whisper model — only text leaves the server, for embedding. Transcripts and documents are chunked (up to 512 characters with 64 overlap, ending between words so that an equipment ID is not cut short), embedded with Granite, and stored in the text collection. When a machine recording accompanies an entry, its acoustic fingerprint is stored with the full fix description attached as metadata.

### Cross-modal retrieval

An audio query searches the acoustic collection first, and the repair text attached to the closest matches is pulled into the context. A semantic search over the text collection runs alongside it. The assistant shows the retrieved excerpts with their vector record IDs. A recording's acoustic similarity is one minus its cosine distance. The score describes sound features and cannot establish a fault probability.

Include an explicit label such as `Machine ID: SP-200` in the question and the capture title or notes. New single-asset entries carry that label across chunks. Search prioritizes indexed matches and also checks the titles and text of older retrieved excerpts. With an explicit ID, only matching evidence goes to Granite. Other results remain available for reference. When an audio match has no explicit equipment ID, the assistant shows the excerpts and requests the equipment ID, symptoms and operating conditions before generating maintenance guidance. An audio-only query searches the acoustic collection directly. Empty or silent recordings yield no acoustic match. Written symptoms can still retrieve text evidence when audio retrieval fails. An equipment ID alone or an explicit incident lookup returns matching excerpts and asks for the current symptom. If retrieval is interrupted, the assistant asks for a retry. When generation fails, it still displays the retrieved records.

### Independent recording check

The evaluation saves and queries recordings through the real ingest and query pipelines in a temporary store. The library starts with 160 recordings of 16 machines from the MIMII subset published by WSU. The queries come from 12 other machines in the DCASE 2020 Task 2 dataset, which were not used to build the fingerprint.

| Query | Result |
|---|---:|
| Later recording of a machine in the library: that machine is among the three recordings shown | **227 of 240 (95%)** |
| Later recording of a machine in the library: that machine is shown first | **189 of 240 (79%)** |
| Machine that is not in the library: the first recording shown is the same type of machine | **360 of 480 (75%)** |

Place the MIMII subset in `data/reliability/mimii/` and the fan, pump, slider and valve archives (`eval_data_train_*.zip`) in `data/reliability/dcase2020/`. Then run from the repository root:

```bash
python -m ai.evaluate_retrieval data/reliability/mimii data/reliability/dcase2020
```

The results describe retrieval, not fault diagnosis. MIMII is by Purohit et al. (Hitachi, 2019) under CC BY-SA 4.0: [pinned subset](https://github.com/WSU-AI-in-ME/ai-in-me-1/tree/8ad4f4bf0a4a7e506b9660e94d31f4b2310e2b47/data/mimii) · [original dataset](https://doi.org/10.5281/zenodo.3384388). The [DCASE 2020 Task 2 additional training dataset](https://zenodo.org/records/3727685) is under CC BY-NC-SA 4.0.

To check the configured embedding and generation models with a synthetic, unconfirmed press incident, run `FORGEMEMORY_TEST_LIVE=1 DEMO_MODE=false python -m unittest -v ai.test_live_answers`. This opt-in check uses the configured account, verifies a source citation and prints both answers for review. A reviewer must still check whether the answer preserves uncertainty, avoids invented parts and gives safe guidance.

### Regression tests and API checks

The regression suite exercises two failures that can change an engineer’s decision. One fixture puts another press first in the search results and checks which excerpts actually enter the generation prompt. Another submits a typed note with a document and checks that both texts reach the index and the library. Run the suite from the repository root:

```bash
docker compose run --rm --no-deps \
  -e DEMO_MODE=true -e CHROMA_HOST= -e CHROMA_PERSIST_DIR=/tmp/fm-test \
  -e DATABASE_URL=sqlite:// backend python -m unittest -v ai.test_pipelines ai.test_ai_service test_ingest
```

The suite now has 27 tests, including equipment IDs at chunk boundaries, rebuilding the search indexes and the AI service client. The earlier recorded local checks included 14 passing regressions, a production frontend build, and a browser check from upload through playback and source display. After a Chroma backup, restore and container replacement, seven library entries retained their text and audio hashes. In a separate test with up to four concurrent queries, all 12 pump and valve requests returned a source for the requested equipment. These checks are repeatable locally. The repository has no push or pull-request test workflow.

| API under `/api/v1` | Request and result |
|---|---|
| `POST /ingest`, `POST /ingest/voice` | Submit a title with notes or a file as multipart form data. The voice route accepts a recording and optional notes. Both return a library record ID. |
| `POST /query`, `POST /query/multimodal` | Send a JSON question or a multipart recording with an optional question. The response contains `answer` and `context`, including the retrieved excerpts. |
| `GET /knowledge`, `GET /knowledge/{id}` | Page through saved records with `skip` and `limit`, or fetch one record by ID. |

The last live-model check stopped at watsonx authentication. Citation accuracy and adherence to safety instructions in real Granite answers still require validation.

### Demo mode

Set `DEMO_MODE=true` to run the full stack without an AI service; generation and embeddings return stubbed values so the app flow can be tested end to end.

## Limitations

- Similar sounds can have different causes. Background noise, microphone position, operating speed and load affect retrieval.
- Search depends on the quality and coverage of the plant’s records. A nearest neighbor can be unrelated. The prompt asks Granite to withhold unsupported conclusions. No field-calibrated relevance threshold is available.
- Categories describe work such as Maintenance or Safety. Equipment aliases and free-form names have no authoritative mapping. Older records without an indexed ID can only match within the retrieved candidates. Excerpts have vector IDs, without a reliable link to a library row, author or date.
- ForgeMemory cannot independently diagnose equipment. Qualified personnel must use official manuals, approved SOPs and site safety procedures. Field diagnostic performance and downtime reductions have yet to be validated. Demo responses exercise the application flow only.
- Enterprise deployment requires additional security and system integration review.

---

## Quick Start

### Prerequisites

- Docker & Docker Compose
- An AI service: a free [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/) token, an [IBM watsonx](https://www.ibm.com/watsonx) API key, or `DEMO_MODE=true`
- For manual setup: Python 3.10+, Node.js 18+

### 1. Clone and configure

```bash
git clone https://github.com/clicelee/ForgeMemory.git
cd ForgeMemory
cp .env.example .env
# fill in the settings of your AI service
```

### Existing Docker installations

The pinned Chroma image stores its index under `/data`. Earlier Compose files mounted the named volume at `/chroma/chroma`. If you used that configuration, inspect the running container’s `/config.yaml` and mounts **before** replacing it. If its live index is outside the named volume, stop writes and stop Chroma, retain the old container, and copy the complete persist directory (SQLite database and vector segments) to a separate backup. Restore into an empty volume mounted at `/data`, then verify existing record IDs and a known query. Keep any existing volumes and backup until verification succeeds. PostgreSQL records and uploaded audio need their own backups.

Recordings saved with an earlier version need to be indexed again once. The command reads the saved audio files and can be repeated:

```bash
docker compose exec backend python -m ai.reindex_audio
```

Switching to another embedding model starts a new text index. Bring the saved text over with `python -m ai.reindex_text`. The backend logs a warning while records are missing from either index.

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
pip install -r requirements.txt -r ../ai/requirements.txt -r ../ai/requirements-full.txt
# Load the root project settings into the backend process
set -a
. ../.env
set +a
export CHROMA_HOST=localhost CHROMA_PORT=8001
PYTHONPATH=.. uvicorn main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
VITE_API_URL=http://localhost:8000/api/v1 npm run dev
```

### 4. Free hosting

With `LIGHT_SERVER=true` the backend fits into 512 MB of memory, for example on a free [Render](https://render.com/docs/free) web service. It leaves out speech recognition. Free servers lose saved files when they sleep, so an empty library is filled with sample records after every start.

| Render setting | Value |
|---|---|
| Dockerfile path | `backend/Dockerfile` |
| Health check path | `/api/v1/health` |
| `LIGHT_SERVER` | `true` |
| `AI_BASE_URL` | `https://api.cloudflare.com/client/v4/accounts/<account ID>/ai/v1` |
| `AI_API_KEY` | Cloudflare API token with permission for Workers AI |

Leave `DATABASE_URL` and `CHROMA_HOST` unset to keep everything inside the container.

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
│   ├── utils/               # AI service client, vector store, audio features
│   └── prompts/             # Prompt templates
├── docker-compose.yml       # frontend + backend + PostgreSQL + ChromaDB
└── .env.example
```

---

## License

MIT — see [LICENSE](LICENSE).
