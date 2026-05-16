from ai.utils.text_chunker import text_chunker
from ai.utils.vector_store import vector_store
from ai.utils.granite_client import granite_client
from ai.utils.audio_processor import audio_processor
import uuid
from typing import Dict, Any, List, Optional

class IngestPipeline:
    def __init__(self):
        pass

    async def run(self, title: str, content: str, category: str, source_type: str, source_name: str, audio_path: Optional[str] = None) -> Dict[str, Any]:
        # 1. Audio Feature Extraction (if audio_path provided)
        audio_ingested = False
        if audio_path and source_type == "voice":
            features = audio_processor.extract_features(audio_path)
            if features is not None:
                audio_id = f"audio_{uuid.uuid4()}"
                vector_store.add_audio_features(
                    features=[features],
                    metadatas=[{"title": title, "category": category, "source_name": source_name, "text_content": content}],
                    ids=[audio_id]
                )
                audio_ingested = True

        # 2. Chunking and Text Vector Storage
        chunks = text_chunker.chunk_text(content)
        ids = [str(uuid.uuid4()) for _ in chunks]
        metadatas = [{"title": title, "category": category, "source_type": source_type, "source_name": source_name} for _ in chunks]
        
        vector_store.add_documents(chunks, metadatas, ids)
        
        return {
            "title": title,
            "chunks_count": len(chunks),
            "audio_ingested": audio_ingested,
            "status": "ingested"
        }

ingest_pipeline = IngestPipeline()
