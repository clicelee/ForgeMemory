from ai.pipelines.ingest_pipeline import ingest_pipeline
from ai.pipelines.rag_pipeline import rag_pipeline
from ai.pipelines.stt_pipeline import stt_pipeline
from typing import Dict, Any

class AIService:
    async def ingest_data(self, title: str, content: str, category: str, source_type: str, source_name: str, audio_path: str = None) -> Dict[str, Any]:
        return await ingest_pipeline.run(title, content, category, source_type, source_name, audio_path=audio_path)

    async def process_query(self, question: str, audio_path: str = None) -> Dict[str, Any]:
        return await rag_pipeline.run(question, audio_path=audio_path)

    def transcribe_audio(self, audio_path: str) -> str:
        return stt_pipeline.transcribe(audio_path)

ai_service = AIService()
