from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import db_models, schemas
from app.services.ai_service import ai_service
from typing import Optional
import logging
import os
import tempfile

logger = logging.getLogger(__name__)

router = APIRouter()

async def _run_query(db: Session, question: str, audio_path: Optional[str] = None) -> schemas.QueryResponse:
    result = await ai_service.process_query(question, audio_path=audio_path)

    chat_entry = db_models.ChatHistory(
        question=question,
        answer=result["answer"],
        context_used=result["context"]
    )
    db.add(chat_entry)
    db.commit()

    return schemas.QueryResponse(answer=result["answer"], context=result["context"])

@router.post("/query", response_model=schemas.QueryResponse)
async def query_knowledge(request: schemas.QueryRequest, db: Session = Depends(get_db)):
    if not request.question.strip():
        raise HTTPException(status_code=422, detail="Provide a maintenance question.")
    try:
        return await _run_query(db, request.question)
    except Exception as e:
        logger.error(f"Error in query_knowledge: {str(e)}")
        raise HTTPException(status_code=503, detail="Maintenance query unavailable. Please retry.") from e

@router.post("/query/multimodal", response_model=schemas.QueryResponse)
async def query_multimodal(
    question: str = Form(""),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    if not file and not question.strip():
        raise HTTPException(status_code=422, detail="Provide a question or an audio file.")
    tmp_path = None
    if file:
        suffix = os.path.splitext(file.filename)[1] or ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

    try:
        return await _run_query(db, question, audio_path=tmp_path)
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
