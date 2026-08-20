from ai.utils.text_chunker import text_chunker
from ai.utils.vector_store import vector_store
from ai.utils.audio_processor import audio_processor
from ai.utils.equipment import equipment_ids
import uuid
from typing import Dict, Any, Optional

class IngestPipeline:
    async def run(self, title: str, content: str, category: str, source_type: str, source_name: str, audio_path: Optional[str] = None) -> Dict[str, Any]:
        metadata = {"title": title, "category": category, "source_name": source_name}
        assets = equipment_ids(f"{title}\n{content}")
        if len(assets) == 1:
            metadata["equipment_id"] = assets.pop()

        chunks = text_chunker.chunk_text(content)
        ids = [str(uuid.uuid4()) for _ in chunks]
        metadatas = [{**metadata, "source_type": source_type} for _ in chunks]

        features = None
        if audio_path and source_type == "voice":
            features = audio_processor.extract_features(audio_path)

        # A failed embedding request must never leave a searchable audio-only record.
        vector_store.add_documents(chunks, metadatas, ids)
        if features is not None:
            audio_id = f"audio_{uuid.uuid4()}"
            try:
                vector_store.add_audio_features(
                    features=[features],
                    metadatas=[{**metadata, "text_content": content}],
                    ids=[audio_id],
                )
            except Exception:
                # Limit compensation to IDs allocated for this capture.
                vector_store.collection.delete(ids=ids)
                vector_store.audio_collection.delete(ids=[audio_id])
                raise

        return {
            "title": title,
            "chunks_count": len(chunks),
            "audio_ingested": features is not None,
            "status": "ingested"
        }

ingest_pipeline = IngestPipeline()
