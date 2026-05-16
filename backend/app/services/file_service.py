import pandas as pd
from PyPDF2 import PdfReader
from fastapi import UploadFile, HTTPException
import io
from typing import List

class FileService:
    @staticmethod
    async def parse_file(file: UploadFile) -> str:
        content_type = file.content_type
        filename = file.filename
        
        try:
            if content_type == "text/plain":
                content = await file.read()
                return content.decode("utf-8")
            
            elif content_type == "application/pdf":
                content = await file.read()
                pdf_reader = PdfReader(io.BytesIO(content))
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return text
            
            elif content_type == "text/csv":
                content = await file.read()
                df = pd.read_csv(io.BytesIO(content))
                return df.to_string()
            
            elif filename.endswith(".docx"):
                # Simplified docx handling if needed, or use python-docx
                from docx import Document
                content = await file.read()
                doc = Document(io.BytesIO(content))
                return "\n".join([para.text for para in doc.paragraphs])
            
            elif content_type.startswith("audio/") or filename.endswith((".mp3", ".wav", ".m4a")):
                # Use Whisper to transcribe audio files uploaded via general ingest
                from app.services.ai_service import ai_service
                import tempfile
                import os
                
                suffix = os.path.splitext(filename)[1]
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(await file.read())
                    tmp_path = tmp.name
                
                try:
                    text = ai_service.transcribe_audio(tmp_path)
                    return text
                finally:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
            
            else:
                raise HTTPException(status_code=400, detail=f"Unsupported file type: {content_type}")
                
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error parsing file {filename}: {str(e)}")

file_service = FileService()
