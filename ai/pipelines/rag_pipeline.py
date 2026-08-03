from ai.utils.vector_store import vector_store
from ai.utils.granite_client import granite_client
from ai.utils.audio_processor import audio_processor
import logging
import os
from typing import List, Optional, Tuple

logger = logging.getLogger(__name__)

PROMPT_TEMPLATE_PATH = os.path.join(os.path.dirname(__file__), "..", "prompts", "qa_prompt.txt")

class RAGPipeline:
    def __init__(self):
        self.top_k = int(os.getenv("RAG_TOP_K", 5))

    async def run(self, question: str, audio_path: Optional[str] = None) -> dict:
        context_list = []
        audio_results = None

        # 1. Audio Retrieval (if audio_path provided)
        if audio_path:
            audio_results, audio_context = self._retrieve_audio_context(audio_path)
            context_list.extend(audio_context)

        # 2. Text Retrieval (Semantic Search)
        context_list.extend(self._retrieve_text_context(question))

        if not context_list:
            return {
                "answer": "I don't have any relevant information in my knowledge base yet.",
                "context": []
            }

        # 3. Generation
        prompt = self._build_prompt("\n---\n".join(context_list), question)
        answer = granite_client.generate(prompt)

        has_audio_match = bool(audio_results and audio_results.get("ids") and len(audio_results["ids"][0]) > 0)

        return {
            "answer": answer,
            "context": context_list,
            "audio_match": has_audio_match
        }

    def _retrieve_audio_context(self, audio_path: str) -> Tuple[Optional[dict], List[str]]:
        features = audio_processor.extract_features(audio_path)
        if features is None:
            return None, []

        results = vector_store.query_audio(features, n_results=3)

        # The metadata stored alongside a matched sound carries the actual fix text
        contexts = []
        if results.get("metadatas") and len(results["metadatas"]) > 0:
            for meta in results["metadatas"][0]:
                if "text_content" in meta:
                    contexts.append(f"[Found via Acoustic Match] {meta['text_content']}")
                elif "content" in meta:
                    contexts.append(f"[Found via Acoustic Match] {meta['content']}")
        return results, contexts

    def _retrieve_text_context(self, question: str) -> List[str]:
        contexts = []
        try:
            results = vector_store.query(question, n_results=self.top_k)
            if results.get("documents") and len(results["documents"]) > 0:
                for doc in results["documents"][0]:
                    if doc.strip():
                        contexts.append(f"[Knowledge Entry] {doc}")

            # Metadata of text results also carries titles/categories worth surfacing
            if results.get("metadatas") and len(results["metadatas"]) > 0:
                for meta in results["metadatas"][0]:
                    if "title" in meta:
                        contexts.append(f"[Context: {meta.get('category', 'General')}] Subject: {meta['title']}")
        except Exception as e:
            logger.warning(f"Text retrieval failed: {str(e)}")
        return contexts

    def _build_prompt(self, context_str: str, question: str) -> str:
        try:
            with open(PROMPT_TEMPLATE_PATH, "r") as f:
                template = f.read()
            return template.format(context=context_str, question=question)
        except Exception as e:
            logger.warning(f"Could not load prompt template: {str(e)}")
            return f"Expert context: {context_str}\n\nQuestion: {question}\n\nDetailed Answer:"

rag_pipeline = RAGPipeline()
