import logging
import math
import os
from pathlib import Path
from typing import Optional

from ai.utils.audio_processor import audio_processor
from ai.utils.equipment import equipment_ids, is_equipment_lookup
from ai.utils.granite_client import granite_client
from ai.utils.vector_store import vector_store

logger = logging.getLogger(__name__)
PROMPT_TEMPLATE_PATH = Path(__file__).resolve().parents[1] / "prompts" / "qa_prompt.txt"
INSUFFICIENT = ("No sufficiently relevant maintenance records were found. Please provide additional "
                "information about the equipment, operating conditions, or alarm codes. Follow the approved "
                "SOP and site safety procedures for any hazardous inspection.")


SEARCH_UNAVAILABLE = "Maintenance record search was interrupted. Please retry before drawing conclusions."
AUDIO_UNREADABLE = "No usable audio signal was found. Upload a recording with audible machine sound or describe the symptoms."
GENERATION_UNAVAILABLE = "The maintenance assistant could not generate an answer. Review the retrieved records below or retry."


def rows(results, field):
    batches = results.get(field) if isinstance(results, dict) else None
    return batches[0] if isinstance(batches, list) and batches and isinstance(batches[0], list) else []


def excerpts(results, acoustic, requested):
    metadata = rows(results, "metadatas")
    documents = rows(results, "documents")
    distances = rows(results, "distances")
    for i, record_id in enumerate(rows(results, "ids")):
        if not isinstance(record_id, str) or not record_id.strip():
            continue
        meta = metadata[i] if i < len(metadata) and isinstance(metadata[i], dict) else {}
        if acoustic:
            content = meta.get("text_content") or meta.get("content")
        else:
            content = documents[i] if i < len(documents) else None
        if not isinstance(content, str) or not content.strip():
            continue
        content = content.strip()
        if content == "Audio recorded with no clear speech or text." or content.startswith("(Auto-detected from known acoustic signature:"):
            continue

        assets = equipment_ids(f"{meta.get('title', '')}\n{content}")
        if isinstance(meta.get("equipment_id"), str):
            assets.add(meta["equipment_id"].casefold())
        same = bool(requested and assets == requested and len(requested) == 1)
        if same:
            status = "Same equipment"
        elif requested and assets and assets.isdisjoint(requested):
            status = "Other equipment — reference only"
        else:
            status = "Equipment match unverified"
        labels = ["Acoustic Match" if acoustic else "Text Match", status, f"Record {record_id}"]
        if assets:
            labels.append("Equipment ID " + ", ".join(sorted(assets)))
        for field in ("title", "category", "source_name"):
            if meta.get(field):
                labels.append(f"{field}: {meta[field]}")
        if i < len(distances):
            distance = distances[i]
            if not isinstance(distance, (int, float)) or not math.isfinite(distance):
                continue
            if acoustic:
                labels.append(f"Acoustic Similarity {1 - distance:.3f} (cosine)")
        yield record_id, same, " | ".join(labels) + "\n" + content


class RAGPipeline:
    def __init__(self):
        self.top_k = int(os.getenv("RAG_TOP_K", 5))

    async def run(self, question: str, audio_path: Optional[str] = None) -> dict:
        # Older clients submit this placeholder when the user attaches only a recording.
        audio_only = bool(audio_path) and question.strip() in ("", "Find similar past incidents for this recording.")
        requested = equipment_ids(question)
        filters = [None]
        if len(requested) == 1:
            filters.insert(0, {"equipment_id": next(iter(requested))})

        features = audio_processor.extract_features(audio_path) if audio_path else None
        if audio_only and features is None:
            return {"answer": AUDIO_UNREADABLE, "context": [], "audio_match": False}

        primary, references = {}, {}
        search_failed = False
        for where in filters:
            for acoustic in (True, False):
                if (acoustic and features is None) or (not acoustic and audio_only):
                    continue
                try:
                    if acoustic:
                        results = vector_store.query_audio(features, n_results=3, where=where)
                    else:
                        results = vector_store.query(question, n_results=self.top_k, where=where)
                except Exception as exc:
                    search_failed = True
                    logger.warning("%s retrieval failed: %s", "Audio" if acoustic else "Text", exc)
                    continue
                for record_id, same, excerpt in excerpts(results, acoustic, requested):
                    target = primary if same or not requested else references
                    target[(acoustic, record_id)] = excerpt

        context = [*primary.values(), *references.values()]
        if not primary:
            return {"answer": SEARCH_UNAVAILABLE if search_failed else INSUFFICIENT, "context": context, "audio_match": False}

        has_audio = any(acoustic for acoustic, _ in primary)
        if has_audio and not requested:
            return {
                "answer": ("Review the acoustically similar recordings below. Equipment identity and cause "
                           "are unverified. Provide the machine ID, observed symptom and operating conditions "
                           "to compare the maintenance history."),
                "context": context,
                "audio_match": True,
            }

        if requested and is_equipment_lookup(question):
            return {
                "answer": ("Matching equipment records are listed below. Describe the current symptom, "
                           "load or alarm code to assess possible causes."),
                "context": context,
                "audio_match": has_audio,
            }

        prompt = PROMPT_TEMPLATE_PATH.read_text(encoding="utf-8").format(
            context="\n---\n".join(primary.values()), question=question
        )
        try:
            answer = granite_client.generate(prompt)
        except Exception as exc:
            logger.warning("Answer generation failed (%s)", type(exc).__name__)
            answer = None
        if not isinstance(answer, str) or not answer.strip():
            answer = GENERATION_UNAVAILABLE
        return {"answer": answer, "context": context,
                "audio_match": has_audio}


rag_pipeline = RAGPipeline()
