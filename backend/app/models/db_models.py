from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class Knowledge(Base):
    __tablename__ = "knowledge"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    content = Column(Text)
    category = Column(String, index=True, default="General")  # Maintenance, Safety, Operations, etc.
    source_type = Column(String)  # voice, file, text
    source_name = Column(String, nullable=True)
    structured_data = Column(JSON, nullable=True)  # Store IBM Granite structured output
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text)
    answer = Column(Text)
    context_used = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
