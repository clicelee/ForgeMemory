from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import db_models, schemas
from app.services.file_service import file_service
from app.services.ai_service import ai_service
from typing import Optional
import logging

router = APIRouter()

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
        source_name = "manual_input"
        source_type = "text"

        if file:
            try:
                final_content = await file_service.parse_file(file)
                source_name = file.filename
                source_type = "file"
            except Exception as fe:
                logging.error(f"File parsing error: {str(fe)}")
                raise HTTPException(status_code=500, detail=f"Failed to parse file: {str(fe)}")

        # AI Service integration
        try:
            ai_result = await ai_service.ingest_data(
                title=title,
                content=final_content,
                category=category,
                source_type=source_type,
                source_name=source_name
            )
        except Exception as ae:
            logging.error(f"AI Service error: {str(ae)}")
            raise HTTPException(status_code=500, detail=f"AI processing failed: {str(ae)}. Check your API keys and connection.")
        
        db_knowledge = db_models.Knowledge(
            title=title,
            content=final_content,
            category=category,
            source_type=source_type,
            source_name=source_name,
            structured_data=ai_result.get("structured_data")
        )
        db.add(db_knowledge)
        db.commit()
        db.refresh(db_knowledge)

        return schemas.IngestResponse(id=db_knowledge.id, title=db_knowledge.title)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Unexpected ingestion error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.post("/ingest/voice", response_model=schemas.IngestResponse)
async def ingest_voice(
    title: str = Form(...),
    category: str = Form("General"),
    content: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    import tempfile
    import os
    suffix = os.path.splitext(file.filename)[1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        # 1. Transcribe
        try:
            transcribed_content = ai_service.transcribe_audio(tmp_path)
            
            # Combine manually typed content with transcribed text
            final_content = ""
            if content and transcribed_content:
                final_content = f"Instructions/Notes:\n{content}\n\nTranscribed Audio:\n{transcribed_content}"
            elif content:
                final_content = content
            elif transcribed_content:
                final_content = transcribed_content
            else:
                final_content = "Audio recorded with no clear speech or text."
                
        except Exception as te:
            logging.error(f"STT Error: {str(te)}")
            raise HTTPException(status_code=500, detail=f"Speech-to-Text failed: {str(te)}")
        
        # 2. Ingest
        try:
            ai_result = await ai_service.ingest_data(
                title=title,
                content=final_content,
                category=category,
                source_type="voice",
                source_name=file.filename,
                audio_path=tmp_path
            )
        except Exception as ae:
            logging.error(f"AI Service error (voice): {str(ae)}")
            raise HTTPException(status_code=500, detail=f"AI processing failed for voice: {str(ae)}")

        db_knowledge = db_models.Knowledge(
            title=title,
            content=final_content,
            category=category,
            source_type="voice",
            source_name=file.filename,
            structured_data=ai_result.get("structured_data")
        )
        db.add(db_knowledge)
        db.commit()
        db.refresh(db_knowledge)

        return schemas.IngestResponse(id=db_knowledge.id, title=db_knowledge.title)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Unexpected voice ingestion error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
