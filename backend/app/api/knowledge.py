from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import db_models, schemas
from typing import List

router = APIRouter()

@router.get("/knowledge", response_model=List[schemas.KnowledgeResponse])
def list_knowledge(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    knowledge = db.query(db_models.Knowledge).offset(skip).limit(limit).all()
    return knowledge

@router.get("/knowledge/{knowledge_id}", response_model=schemas.KnowledgeResponse)
def get_knowledge(knowledge_id: int, db: Session = Depends(get_db)):
    knowledge = db.query(db_models.Knowledge).filter(db_models.Knowledge.id == knowledge_id).first()
    if knowledge is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Knowledge not found")
    return knowledge
