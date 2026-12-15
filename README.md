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
| **Acoustic Incident Search** | Machine sounds are converted to acoustic signatures and matched against past incident recordings. |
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

Compose runs four services. Vite proxies `/api` and `/static/audio/` to the backend. Inside the backend, Whisper transcribes voice notes and librosa builds 40-dimensional acoustic signatures. SQLAlchemy writes library and chat records to PostgreSQL. The Chroma HTTP client reads and writes separate text and audio indexes at `chromadb:8000` (host port `8001`). Original recordings live in the bind-mounted `backend/static/audio/` directory. In live mode, the backend sends text to watsonx.ai for embeddings and sends the question and selected excerpts for generation. [Compose configuration](docker-compose.yml) · [Vite proxy](frontend/vite.config.ts) · [Vector collections](ai/utils/vector_store.py)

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
  └── librosa → acoustic signature (how each frequency band fluctuates)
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
LLM              IBM watsonx.ai — ibm/granite-8b-code-instruct
Embeddings       IBM watsonx.ai — ibm/granite-embedding-278m-multilingual
Vector Store     ChromaDB (text and acoustic collections)
Speech-to-Text   OpenAI Whisper, run locally
Audio Analysis   librosa (per-band mel energy fluctuation)
Deployment       Docker Compose
```

---

## Technical Deep Dive

### Acoustic fingerprinting

Machine noise is treated as a signal, not as speech. librosa splits a recording into 40 mel frequency bands and measures how strongly the level of each band fluctuates over time, in dB. Those 40 values form the acoustic signature. Recording volume shifts every band equally and cancels out, and silent frames are ignored. Signatures are stored in a dedicated ChromaDB collection with cosine distance, so "what does this sound like?" becomes a nearest-neighbor query over past incidents.

### Ingestion pipeline

Voice notes are transcribed by a local Whisper model — only text leaves the server, for embedding. Transcripts and documents are chunked (up to 512 characters with 64 overlap, ending between words so that an equipment ID is not cut short), embedded with Granite, and stored in the text collection. When a machine recording accompanies an entry, its acoustic signature is stored with the full fix description attached as metadata.

### Cross-modal retrieval

An audio query searches the acoustic collection first, and the repair text attached to the closest matches is pulled into the context. A semantic search over the text collection runs alongside it. The assistant shows the retrieved excerpts with their vector record IDs. A recording's acoustic similarity is one minus its cosine distance. The score describes sound features and cannot establish a fault probability.

Include an explicit label such as `Machine ID: SP-200` in the question and the capture title or notes. New single-asset entries carry that label across chunks. Search prioritizes indexed matches and also checks the titles and text of older retrieved excerpts. With an explicit ID, only matching evidence goes to Granite. Other results remain available for reference. When an audio match has no explicit equipment ID, the assistant shows the excerpts and requests the equipment ID, symptoms and operating conditions before generating maintenance guidance. An audio-only query searches the acoustic collection directly. Empty or silent recordings yield no acoustic match. Written symptoms can still retrieve text evidence when audio retrieval fails. An equipment ID alone or an explicit incident lookup returns matching excerpts and asks for the current symptom. If retrieval is interrupted, the assistant asks for a retry. When generation fails, it still displays the retrieved records.

### Independent recording check

The local evaluation uses the mono MIMII subset published by WSU, derived from Purohit et al. (Hitachi, 2019) under CC BY-SA 4.0. The evaluator checks the supplied SHA-256 hashes and rejects repeated files. Place the subset's `audio/` and `metadata.csv` together in `data/reliability/mimii/` and retain its license. From the repository root, run `python -m ai.evaluate_retrieval data/reliability/mimii`. The script uses a temporary local vector store. [Pinned audio and attribution](https://github.com/WSU-AI-in-ME/ai-in-me-1/tree/8ad4f4bf0a4a7e506b9660e94d31f4b2310e2b47/data/mimii) · [Original MIMII dataset](https://doi.org/10.5281/zenodo.3384388)

With 40 normal recordings from ID 00 as references, the first acoustic result matched the machine type on **35 of 80** normal recordings from IDs 04 and 06 (fan 11/20, pump 6/20, slider 0/20, valve 18/20). All 80 queries requested equipment context. The signature was chosen on IDs 00 and 02 only, then measured on IDs 04 and 06.

| Check on recordings not used to choose the signature | Previous signature | Current signature |
|---|---:|---:|
| Nearest other recording is from the same machine (8 machines) | 44/80 | **69/80** |
| Same check, excluding that machine's segments within 50 positions | 33/80 | **58/80** |
| Machine type of an unseen unit | 30/80 | 35/80 |
| Machine type, half amplitude | 28/80 | 35/80 |
| Machine type, white noise at 10 dB SNR | 23/80 | 26/80 |
| Machine type, 0.5 s silent lead-in | 36/80 | 35/80 |
| Normal or anomalous state of fan ID 06, fixed split (normal, anomalous) | 7/10, 7/10 | 4/10, 8/10 |
| Same state check, balanced accuracy over all 70 recordings | 57% | 75% |

Finding earlier recordings of the same machine improved clearly. Recognizing the type of an unseen unit did not: the change from 30 to 35 is within chance (paired test, p = 0.49), and pumps and sliders got worse. Use `--stress` for the perturbed rows and `--development` to query ID 02 only while changing features. These IDs have now been measured, so a further change to the signature needs new recordings for an independent check. This subset measures retrieval only. It provides no confirmed repair outcomes or evidence of deployment accuracy.

To check the configured watsonx embedding and generation models with a synthetic, unconfirmed press incident, run `FORGEMEMORY_TEST_LIVE=1 DEMO_MODE=false python -m unittest -v ai.test_live_answers`. This opt-in check uses the configured account, verifies a source citation and prints both answers for review. A reviewer must still check whether the answer preserves uncertainty, avoids invented parts and gives safe guidance.

### Regression tests and API checks

The regression suite exercises two failures that can change an engineer’s decision. One fixture puts another press first in the search results and checks which excerpts actually enter the generation prompt. Another submits a typed note with a document and checks that both texts reach the index and the library. Run the suite from the repository root:

```bash
docker compose run --rm --no-deps \
  -e DEMO_MODE=true -e CHROMA_HOST= -e CHROMA_PERSIST_DIR=/tmp/fm-test \
  -e DATABASE_URL=sqlite:// backend python -m unittest -v ai.test_pipelines test_ingest
```

The suite now has 19 tests, including equipment IDs at chunk boundaries and rebuilding the acoustic index. The earlier recorded local checks included 14 passing regressions, a production frontend build, and a browser check from upload through playback and source display. After a Chroma backup, restore and container replacement, seven library entries retained their text and audio hashes. In a separate test with up to four concurrent queries, all 12 pump and valve requests returned a source for the requested equipment. These checks are repeatable locally. The repository has no push or pull-request test workflow.

| API under `/api/v1` | Request and result |
|---|---|
| `POST /ingest`, `POST /ingest/voice` | Submit a title with notes or a file as multipart form data. The voice route accepts a recording and optional notes. Both return a library record ID. |
| `POST /query`, `POST /query/multimodal` | Send a JSON question or a multipart recording with an optional question. The response contains `answer` and `context`, including the retrieved excerpts. |
| `GET /knowledge`, `GET /knowledge/{id}` | Page through saved records with `skip` and `limit`, or fetch one record by ID. |

The last live-model check stopped at watsonx authentication. Citation accuracy and adherence to safety instructions in real Granite answers still require validation.

### Demo mode

Set `DEMO_MODE=true` to run the full stack without watsonx credentials; generation and embeddings return stubbed values so the app flow can be tested end to end.

## Limitations

- Similar sounds can have different causes. Background noise, microphone position, operating speed and load affect retrieval. The signature describes fluctuation, so it can miss a fault that only changes a steady tone, and it does not reliably recognize the type of a machine that has no recordings yet.
- Search depends on the quality and coverage of the plant’s records. A nearest neighbor can be unrelated. The prompt asks Granite to withhold unsupported conclusions. No field-calibrated relevance threshold is available.
- Categories describe work such as Maintenance or Safety. Equipment aliases and free-form names have no authoritative mapping. Older records without an indexed ID can only match within the retrieved candidates. Excerpts have vector IDs, without a reliable link to a library row, author or date.
- ForgeMemory cannot independently diagnose equipment. Qualified personnel must use official manuals, approved SOPs and site safety procedures. Field diagnostic performance and downtime reductions have yet to be validated. Demo responses exercise the application flow only.
- Enterprise deployment requires additional security and system integration review.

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

### Existing Docker installations

The pinned Chroma image stores its index under `/data`. Earlier Compose files mounted the named volume at `/chroma/chroma`. If you used that configuration, inspect the running container’s `/config.yaml` and mounts **before** replacing it. If its live index is outside the named volume, stop writes and stop Chroma, retain the old container, and copy the complete persist directory (SQLite database and vector segments) to a separate backup. Restore into an empty volume mounted at `/data`, then verify existing record IDs and a known query. Keep any existing volumes and backup until verification succeeds. PostgreSQL records and uploaded audio need their own backups.

The acoustic signature format has changed, so earlier recordings do not appear in acoustic search until they are indexed again. The backend logs a warning while any are missing. Run this once after updating. It reads the saved recordings, keeps the previous index and can be repeated:

```bash
docker compose exec backend python -m ai.reindex_audio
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
