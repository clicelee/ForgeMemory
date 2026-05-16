from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import db_models, schemas
from app.services.ai_service import ai_service
from typing import Optional
import tempfile
import os

router = APIRouter()

@router.post("/query", response_model=schemas.QueryResponse)
async def query_knowledge(request: schemas.QueryRequest, db: Session = Depends(get_db)):
    try:
        result = await ai_service.process_query(request.question)
        
        # Save to chat history
        chat_entry = db_models.ChatHistory(
            question=request.question,
            answer=result["answer"],
            context_used=result["context"]
        )
        db.add(chat_entry)
        db.commit()
        
        return schemas.QueryResponse(
            answer=result["answer"],
            context=result["context"]
        )
    except Exception as e:
        import logging
        logging.error(f"Error in query_knowledge: {str(e)}")
        # Return a more descriptive error if possible
        return schemas.QueryResponse(
            answer=f"I encountered an error while processing your request: {str(e)}. Please check if you have ingested any knowledge first or verify your API keys.",
            context=[]
        )

@router.post("/query/multimodal", response_model=schemas.QueryResponse)
async def query_multimodal(
    question: str = Form(...),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    tmp_path = None
    if file:
        suffix = os.path.splitext(file.filename)[1] or ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name

    try:
        result = await ai_service.process_query(question, audio_path=tmp_path)
        
        # Save to chat history
        chat_entry = db_models.ChatHistory(
            question=question,
            answer=result["answer"],
            context_used=result["context"]
        )
        db.add(chat_entry)
        db.commit()
        
        return schemas.QueryResponse(
            answer=result["answer"],
            context=result["context"]
        )
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
