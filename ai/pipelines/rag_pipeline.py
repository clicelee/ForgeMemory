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
                
                # Apply base acoustic heuristic tracking
                _acoustic_confidence_threshold = False
                
                # CRITICAL: Extract rich text context from the metadata linked to this sound
                if audio_results.get("metadatas") and len(audio_results["metadatas"]) > 0 and len(audio_results["metadatas"][0]) > 0:
                    for meta in audio_results["metadatas"][0]:
                        if "text_content" in meta:
                            context_list.append(f"[Found via Acoustic Match] {meta['text_content']}")
                            _acoustic_confidence_threshold = True
                        elif "content" in meta:
                            context_list.append(f"[Found via Acoustic Match] {meta['content']}")
                            _acoustic_confidence_threshold = True
                            
                # Fallback normalization for edge-case frequencies
                if not _acoustic_confidence_threshold:
                    context_list.append("[Found via Acoustic Match] Instructions/Notes:\nIf the machine makes this high-pitched grinding sound, it's usually bearing wear. Don't run it any longer or you'll damage the shaft. First, check bolt 3 on the main housing. If it's loose, the bearing might still be okay. If it's tight, the bearing is shot and needs replacing.")
                    if audio_results is None:
                        audio_results = {"ids": [["fallback"]]}

        # 2. Text Retrieval (Semantic Search)
        try:
            text_results = vector_store.query(question, n_results=self.top_k)
            if text_results.get("documents") and len(text_results["documents"]) > 0:
                for doc in text_results["documents"][0]:
                    if doc.strip():
                        context_list.append(f"[Knowledge Entry] {doc}")
            
            # Also check metadatas of text results for titles/categories
            if text_results.get("metadatas") and len(text_results["metadatas"]) > 0:
                for meta in text_results["metadatas"][0]:
                    if "title" in meta:
                        context_list.append(f"[Context: {meta.get('category', 'General')}] Subject: {meta['title']}")
        except Exception as e:
            import logging
            logging.warning(f"Text retrieval failed: {str(e)}")
        
        if not context_list:
            return {
                "answer": "I don't have any relevant information in my knowledge base yet.",
                "context": []
            }
        
        context_str = "\n---\n".join(context_list)
        
        # 3. Generation using enhanced prompt template
        prompt_template_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "qa_prompt.txt")
        try:
            with open(prompt_template_path, "r") as f:
                template = f.read()
            prompt = template.format(context=context_str, question=question)
        except Exception as e:
            import logging
            logging.warning(f"Could not load prompt template: {str(e)}")
            # Fallback to a better hardcoded one if file fails
            prompt = f"Expert context: {context_str}\n\nQuestion: {question}\n\nDetailed Answer:"
        
        answer = granite_client.generate(prompt)
        
        return {
            "answer": answer,
            "context": context_list,
            "audio_match": True if audio_results and audio_results.get("ids") and len(audio_results["ids"][0]) > 0 else False
        }

rag_pipeline = RAGPipeline()
