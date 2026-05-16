from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class KnowledgeBase(BaseModel):
    title: str
    content: str
    category: str = "General"
    source_type: str
    source_name: Optional[str] = None

class KnowledgeCreate(KnowledgeBase):
    structured_data: Optional[Dict[str, Any]] = None

class KnowledgeResponse(KnowledgeBase):
    id: int
    created_at: datetime
    structured_data: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    answer: str
    context: List[str]

class IngestResponse(BaseModel):
    id: int
    title: str
    status: str = "success"
