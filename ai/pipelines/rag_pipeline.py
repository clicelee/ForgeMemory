import logging
import math
import os
from dataclasses import dataclass, field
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
EQUIPMENT_NEEDED = ("Review the acoustically similar recordings below. Equipment identity and cause "
                    "are unverified. Provide the machine ID, observed symptom and operating conditions "
                    "to compare the maintenance history.")
SYMPTOM_NEEDED = ("Matching equipment records are listed below. Describe the current symptom, "
                  "load or alarm code to assess possible causes.")

# Older clients submit this placeholder when the user attaches only a recording.
AUDIO_ONLY_QUESTIONS = ("", "Find similar past incidents for this recording.")
AUDIO_RESULTS = 3


def rows(results, name):
    batches = results.get(name) if isinstance(results, dict) else None
    return batches[0] if isinstance(batches, list) and batches and isinstance(batches[0], list) else []


def is_placeholder(content: str) -> bool:
    """Captures without any spoken or typed information carry no evidence."""
    return (content == "Audio recorded with no clear speech or text."
            or content.startswith("(Auto-detected from known acoustic signature:"))


def record_equipment(meta: dict, content: str) -> set[str]:
    # The indexed ID was read from the whole record. An excerpt may cut an ID short.
    if isinstance(meta.get("equipment_id"), str):
        return {meta["equipment_id"].casefold()}
    return equipment_ids(f"{meta.get('title', '')}\n{content}")


def match_status(assets: set[str], requested: set[str]) -> str:
    if len(requested) == 1 and assets == requested:
        return "Same equipment"
    if requested and assets and assets.isdisjoint(requested):
        return "Other equipment — reference only"
    return "Equipment match unverified"


def excerpts(results, acoustic, requested):
    """Yield (record ID, whether it is the requested equipment, labelled excerpt) for usable results."""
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
        if is_placeholder(content):
            continue

        assets = record_equipment(meta, content)
        status = match_status(assets, requested)
        labels = ["Acoustic Match" if acoustic else "Text Match", status, f"Record {record_id}"]
        if assets:
            labels.append("Equipment ID " + ", ".join(sorted(assets)))
        for name in ("title", "category", "source_name"):
            if meta.get(name):
                labels.append(f"{name}: {meta[name]}")
        if i < len(distances):
            distance = distances[i]
            if not isinstance(distance, (int, float)) or not math.isfinite(distance):
                continue
            if acoustic:
                labels.append(f"Acoustic Similarity {1 - distance:.3f} (cosine)")
        yield record_id, status == "Same equipment", " | ".join(labels) + "\n" + content


@dataclass
class Evidence:
    """Retrieved excerpts, keyed by (acoustic, record ID) so repeated hits are kept once."""
    primary: dict = field(default_factory=dict)  # may support an answer
    references: dict = field(default_factory=dict)  # shown to the engineer only
    search_failed: bool = False

    @property
    def context(self) -> list[str]:
        return [*self.primary.values(), *self.references.values()]

    @property
    def has_audio(self) -> bool:
        return any(acoustic for acoustic, _ in self.primary)


class RAGPipeline:
    def __init__(self):
        self.top_k = int(os.getenv("RAG_TOP_K", 5))

    async def run(self, question: str, audio_path: Optional[str] = None) -> dict:
        audio_only = bool(audio_path) and question.strip() in AUDIO_ONLY_QUESTIONS
        features = audio_processor.extract_features(audio_path) if audio_path else None
        if audio_only and features is None:
            return {"answer": AUDIO_UNREADABLE, "context": [], "audio_match": False}

        requested = equipment_ids(question)
        evidence = self._retrieve(None if audio_only else question, features, requested)
        return {
            "answer": self._answer(question, requested, evidence),
            "context": evidence.context,
            "audio_match": evidence.has_audio,
        }

    def _retrieve(self, question: Optional[str], features, requested: set[str]) -> Evidence:
        searches = []
        if features is not None:
            searches.append((True, lambda where: vector_store.query_audio(
                features, n_results=AUDIO_RESULTS, where=where)))
        if question is not None:
            searches.append((False, lambda where: vector_store.query(
                question, n_results=self.top_k, where=where)))

        # Search the requested machine first, then everything for older records without an indexed ID.
        filters = [None]
        if len(requested) == 1:
            filters.insert(0, {"equipment_id": next(iter(requested))})

        evidence = Evidence()
        for where in filters:
            for acoustic, search in searches:
                try:
                    results = search(where)
                except Exception as exc:
                    evidence.search_failed = True
                    logger.warning("%s retrieval failed: %s", "Audio" if acoustic else "Text", exc)
                    continue
                for record_id, same, excerpt in excerpts(results, acoustic, requested):
                    target = evidence.primary if same or not requested else evidence.references
                    target[(acoustic, record_id)] = excerpt
        return evidence

    def _answer(self, question: str, requested: set[str], evidence: Evidence) -> str:
        """Generate only when the evidence belongs to a known machine or a described symptom."""
        if not evidence.primary:
            return SEARCH_UNAVAILABLE if evidence.search_failed else INSUFFICIENT
        if evidence.has_audio and not requested:
            return EQUIPMENT_NEEDED
        if requested and is_equipment_lookup(question):
            return SYMPTOM_NEEDED
        return self._generate(question, evidence)

    def _generate(self, question: str, evidence: Evidence) -> str:
        prompt = PROMPT_TEMPLATE_PATH.read_text(encoding="utf-8").format(
            context="\n---\n".join(evidence.primary.values()), question=question
        )
        try:
            answer = granite_client.generate(prompt)
        except Exception as exc:
            logger.warning("Answer generation failed (%s)", type(exc).__name__)
            return GENERATION_UNAVAILABLE
        return answer if isinstance(answer, str) and answer.strip() else GENERATION_UNAVAILABLE


rag_pipeline = RAGPipeline()
