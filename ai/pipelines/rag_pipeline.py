from ai.utils.vector_store import vector_store
from ai.utils.granite_client import granite_client
from ai.utils.audio_processor import audio_processor
import os
from typing import Optional, List, Dict, Any

class RAGPipeline:
    def __init__(self):
        self.top_k = int(os.getenv("RAG_TOP_K", 5))

    async def run(self, question: str, audio_path: Optional[str] = None) -> dict:
        context_list = []
        audio_results = None

        # 1. Audio Retrieval (if audio_path provided)
        if audio_path:
            features = audio_processor.extract_features(audio_path)
            if features is not None:
                audio_results = vector_store.query_audio(features, n_results=3)
                # Extract text context from audio metadata if available
                if audio_results.get("metadatas"):
                    for meta in audio_results["metadatas"][0]:
                        if "text_content" in meta:
                            context_list.append(f"[Audio Match] {meta['text_content']}")

        # 2. Text Retrieval
        try:
            text_results = vector_store.query(question, n_results=self.top_k)
            if text_results.get("documents"):
                context_list.extend(text_results["documents"][0])
        except Exception as e:
            import logging
            logging.warning(f"Text retrieval failed: {str(e)}")
        
        if not context_list:
            return {
                "answer": "I don't have any relevant information in my knowledge base yet.",
                "context": []
            }
        
        context_str = "\n---\n".join(context_list)
        
        # 3. Generation
        prompt = f"""
        You are a technical assistant. Use the following context to answer the question.
        The context includes both text documents and information linked to similar sounds recorded previously.
        If the answer is not in the context, say you don't know based on the provided information.
        
        Context:
        {context_str}
        
        Question: {question}
        
        Answer:
        """
        
        answer = granite_client.generate(prompt)
        
        return {
            "answer": answer,
            "context": context_list,
            "audio_match": True if audio_results and audio_results.get("ids") and len(audio_results["ids"][0]) > 0 else False
        }

rag_pipeline = RAGPipeline()
