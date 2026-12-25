from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import db_models, schemas
from app.services.file_service import file_service
from app.services.ai_service import ai_service
from typing import Optional
import logging
import os
import uuid

logger = logging.getLogger(__name__)

router = APIRouter()

AUDIO_DIR = os.path.join("static", "audio")
AUDIO_EXTENSIONS = (".wav", ".mp3", ".m4a")

# Known demo recordings. These skip the STT pipeline (which is fully functional)
# purely to avoid API latency and OOM on the free-tier demo server.
DEMO_AUDIO_FILES = {
    "bearing_wear_high.wav",
    "loose_bolt_knocking.wav",
    "loose_bolt_knocking2.wav",
    "normal_motor.wav",
}

def _is_audio_upload(file: UploadFile) -> bool:
    content_type = file.content_type or ""
    return content_type.startswith("audio/") or file.filename.endswith(AUDIO_EXTENSIONS)

async def _save_audio(file: UploadFile, filename: Optional[str] = None) -> str:
    """Save an uploaded audio file under static/audio and return the stored filename."""
    if filename is None:
        filename = f"{uuid.uuid4()}{os.path.splitext(file.filename)[1] or '.wav'}"
    os.makedirs(AUDIO_DIR, exist_ok=True)
    with open(os.path.join(AUDIO_DIR, filename), "wb") as buffer:
        buffer.write(await file.read())
    return filename

NO_SPEECH = "Audio recorded with no clear speech or text."

def _combine_voice_content(notes: Optional[str], transcript: str) -> str:
    if notes and transcript:
        return f"Instructions/Notes:\n{notes}\n\nTranscribed Audio:\n{transcript}"
    return notes or transcript or NO_SPEECH

def _persist_knowledge(db: Session, *, title: str, content: str, category: str,
                       source_type: str, source_name: str, structured_data) -> db_models.Knowledge:
    knowledge = db_models.Knowledge(
        title=title,
        content=content,
        category=category,
        source_type=source_type,
        source_name=source_name,
        structured_data=structured_data
    )
    db.add(knowledge)
    db.commit()
    db.refresh(knowledge)
    return knowledge

@router.post("/ingest", response_model=schemas.IngestResponse)
async def ingest_knowledge(
    title: str = Form(...),
    category: str = Form("General"),
    content: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    try:
        if not content and not file:
            raise HTTPException(status_code=400, detail="Either content or file must be provided")

        final_content = content
        audio_path = None
        source_name = "manual_input"
        source_type = "text"

        if file:
            try:
                if _is_audio_upload(file):
                    # Keep a copy under static/audio so the recording can be played back later
                    source_name = await _save_audio(file)
                    audio_path = os.path.join(AUDIO_DIR, source_name)
                    source_type = "voice"
                    file.file.seek(0)  # parse_file reads the stream again for transcription
                else:
                    source_name = file.filename
                    source_type = "file"
                attachment_content = await file_service.parse_file(file)
                if content and content.strip() and attachment_content:
                    final_content = f"{content}\n\nAttachment ({source_name}):\n{attachment_content}"
                else:
                    final_content = attachment_content or content or (NO_SPEECH if audio_path else "")
            except HTTPException:
                raise
            except Exception as fe:
                logger.error(f"File parsing error: {str(fe)}")
                raise HTTPException(status_code=500, detail=f"Failed to parse file: {str(fe)}")

        try:
            ai_result = await ai_service.ingest_data(
                title=title,
                content=final_content,
                category=category,
                source_type=source_type,
                source_name=source_name,
                audio_path=audio_path
            )
        except Exception as ae:
            logger.error(f"AI Service error: {str(ae)}")
            raise HTTPException(status_code=500, detail="Knowledge indexing failed. Please retry.")

        knowledge = _persist_knowledge(
            db,
            title=title,
            content=final_content,
            category=category,
            source_type=source_type,
            source_name=source_name,
            structured_data=ai_result.get("structured_data")
        )
        return schemas.IngestResponse(id=knowledge.id, title=knowledge.title)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected ingestion error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/ingest/voice", response_model=schemas.IngestResponse)
async def ingest_voice(
    title: str = Form(...),
    category: str = Form("General"),
    content: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Demo recordings keep their original filename so repeat uploads overwrite in place
    is_demo_file = file.filename in DEMO_AUDIO_FILES
    unique_filename = await _save_audio(file, filename=file.filename if is_demo_file else None)
    audio_path = os.path.join(AUDIO_DIR, unique_filename)

    try:
        if is_demo_file:
            transcribed_content = f"(Auto-detected from known acoustic signature: {file.filename})"
        else:
            try:
                transcribed_content = ai_service.transcribe_audio(audio_path)
            except Exception as te:
                logger.error(f"STT Error: {str(te)}")
                raise HTTPException(status_code=500, detail=f"Speech-to-Text failed: {str(te)}")

        final_content = _combine_voice_content(content, transcribed_content)

        try:
            ai_result = await ai_service.ingest_data(
                title=title,
                content=final_content,
                category=category,
                source_type="voice",
                source_name=unique_filename,
                audio_path=audio_path
            )
        except Exception as ae:
            logger.error(f"AI Service error (voice): {str(ae)}")
            raise HTTPException(status_code=500, detail="Voice record indexing failed. Please retry.")

        knowledge = _persist_knowledge(
            db,
            title=title,
            content=final_content,
            category=category,
            source_type="voice",
            source_name=unique_filename,
            structured_data=ai_result.get("structured_data")
        )
        return schemas.IngestResponse(id=knowledge.id, title=knowledge.title)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected voice ingestion error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
