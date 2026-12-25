import asyncio
import os
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

from ai.pipelines.ingest_pipeline import ingest_pipeline
from ai.pipelines.rag_pipeline import (AUDIO_UNREADABLE, GENERATION_UNAVAILABLE, INSUFFICIENT,
                                       SEARCH_UNAVAILABLE, rag_pipeline)
from ai.reindex_audio import reindex
from ai.utils.audio_processor import audio_processor
from ai.utils.equipment import equipment_ids
from ai.utils.granite_client import granite_client
from ai.utils.text_chunker import TextChunker
from ai.utils.vector_store import AUDIO_COLLECTION_PREFIX, vector_store


class TestAIPipeline(unittest.TestCase):
    def test_text_chunker(self):
        text = "This is a long text that should be split into multiple chunks for vector storage."
        chunks = TextChunker(20, 5).chunk_text(text)
        self.assertGreater(len(chunks), 1)
        self.assertIn("This is a long text", chunks[0])

    def test_chunks_cover_the_text_without_a_redundant_tail(self):
        self.assertEqual(len(TextChunker(512, 64).chunk_text("note " * 100)), 1)
        self.assertEqual(TextChunker(512, 64).chunk_text(""), [])
        for text in ("word " * 400, "x" * 1500, "마찰음 " * 400):
            chunks = TextChunker(512, 64).chunk_text(text)
            self.assertTrue(all(0 < len(chunk) <= 512 for chunk in chunks))
            self.assertEqual(chunks[0] + "".join(chunk[64:] for chunk in chunks[1:]), text)
        with self.assertRaises(ValueError):
            TextChunker(64, 64)

    def test_chunk_boundary_never_names_another_machine(self):
        # The 512-character limit falls inside "SP-200", right after "SP-20".
        prefix = "Machine ID: SP-20"
        text = "x" * (511 - len(prefix)) + " " + prefix + "0 knocking. " + "y" * 600
        for chunk in TextChunker(512, 64).chunk_text(text):
            self.assertLessEqual(equipment_ids(chunk), {"sp-200"})

    def test_indexed_equipment_id_overrides_an_id_cut_short_in_the_excerpt(self):
        hit = {"ids": [["r1"]], "documents": [["Knocking under load. Machine ID: SP-20"]],
               "metadatas": [[{"equipment_id": "sp-200"}]]}
        with (patch.object(vector_store, "query", return_value=hit),
              patch.object(granite_client, "generate", return_value="fixture answer") as generate):
            owner = asyncio.run(rag_pipeline.run("Machine ID: SP-200. Why is it knocking?"))
            self.assertIn("Same equipment", owner["context"][0])
            generate.assert_called_once()
            generate.reset_mock()
            other = asyncio.run(rag_pipeline.run("Machine ID: SP-20. Why is it knocking?"))
            self.assertIn("Other equipment", other["context"][0])
            generate.assert_not_called()

    @patch.dict(os.environ, DEMO_MODE="true")
    def test_ingest_and_rag_mock(self):
        result = asyncio.run(ingest_pipeline.run(
            "Press incident (Machine ID: SP-200)", "Grinding was recorded under load.",
            "Maintenance", "text", "shift-notes"
        ))
        self.assertEqual(result["status"], "ingested")
        result = asyncio.run(rag_pipeline.run("Machine ID: SP-200. Which incidents involved grinding?"))
        self.assertEqual(result["answer"], "This is a mock response in DEMO_MODE.")
        self.assertTrue(any("Same equipment" in s and "Grinding was recorded" in s for s in result["context"]))
        self.assertFalse(result["audio_match"])

    @patch.dict(os.environ, DEMO_MODE="true")
    def test_acoustic_capture_and_other_equipment(self):
        root = Path(__file__).resolve().parents[1]
        backend = root / "backend" if (root / "backend").is_dir() else root
        recording = str(backend / "static/audio/loose_bolt_knocking.wav")
        result = asyncio.run(ingest_pipeline.run(
            "Press noise (Machine ID: AC-12)", "The operator recorded knocking under load.",
            "Maintenance", "voice", "press.wav", audio_path=recording
        ))
        self.assertTrue(result["audio_ingested"])
        with patch.object(granite_client, "generate", return_value="fixture answer") as generate:
            same = asyncio.run(rag_pipeline.run("Machine ID: AC-12. Can I open the housing?", recording))
            self.assertTrue(same["audio_match"])
            prompt = generate.call_args.args[0]
            for phrase in ("Possible Causes", "approved SOPs take precedence", "qualified personnel",
                           "Acoustic Similarity", "operator recorded knocking"):
                self.assertIn(phrase, prompt)
            generate.reset_mock()
            other = asyncio.run(rag_pipeline.run("Machine ID: AC-123. Is it safe to open?", recording))
            self.assertEqual(other["answer"], INSUFFICIENT)
            self.assertTrue(any("Other equipment — reference only" in s for s in other["context"]))
            generate.assert_not_called()

    def test_audio_only_search_never_generates_a_cause_or_uses_generic_text(self):
        hit = {"ids": [["record"]], "metadatas": [[{"text_content": "Previously recorded knocking."}]]}
        with (patch("ai.pipelines.rag_pipeline.audio_processor.extract_features", return_value=[1]),
              patch.object(vector_store, "query_audio", return_value=hit) as search,
              patch.object(vector_store, "query") as text_search,
              patch.object(granite_client, "generate") as generate):
            for question in ("", "Find similar past incidents for this recording."):
                result = asyncio.run(rag_pipeline.run(question, "recording.wav"))
                self.assertTrue(result["audio_match"])
                self.assertIn("machine ID", result["answer"])
                self.assertIn("Previously recorded knocking.", result["context"][0])
            search.return_value = {}
            result = asyncio.run(rag_pipeline.run("", "recording.wav"))
            self.assertEqual(result["answer"], INSUFFICIENT)
            text_search.assert_not_called()
            search.return_value = hit
            text_search.return_value = {}
            result = asyncio.run(rag_pipeline.run("What caused this knocking?", "recording.wav"))
            self.assertTrue(result["audio_match"])
            self.assertIn("machine ID", result["answer"])
            generate.assert_not_called()

    def test_silent_audio_has_no_fingerprint(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "silence.wav"
            with wave.open(str(path), "wb") as out:
                out.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
                out.writeframes(bytes(32000))
            self.assertIsNone(audio_processor.extract_features(str(path)))

    def test_fingerprint_follows_the_kind_of_sound_not_volume_silence_or_speed(self):
        rate = 16000
        rng = np.random.default_rng(0)
        time = np.arange(rate * 8) / rate
        ring = np.arange(rate // 20) / rate
        impact = sum(np.exp(-ring / 0.008) * np.sin(2 * np.pi * f * ring) for f in (900, 2300, 4100))

        def background():
            return 0.03 * rng.standard_normal(time.size)

        def knocking(per_second):
            signal = background()
            for start in np.arange(0.1, 7.9, 1 / per_second):
                at = int(start * rate)
                signal[at:at + ring.size] += 0.3 * impact
            return signal

        knock = knocking(2.5)
        loudness = np.interp(time * 7, np.arange(60), rng.uniform(0.1, 1, 60))
        signals = {
            "knock": knock,
            "knock_quiet": knock * 0.5,
            "knock_late": np.concatenate([np.zeros(rate // 2), knock]),
            "knock_faster": knocking(4.5),
            "grinding": background() + 0.2 * rng.standard_normal(time.size) * loudness,
            "too_short": knock[:rate // 2],
        }
        with tempfile.TemporaryDirectory() as directory:
            vectors = {}
            for name, signal in signals.items():
                path = Path(directory) / f"{name}.wav"
                sf.write(path, signal, rate, subtype="FLOAT")
                vectors[name] = audio_processor.extract_features(str(path))

        def similarity(name):
            a, b = vectors["knock"], vectors[name]
            return a @ b / np.linalg.norm(a) / np.linalg.norm(b)

        self.assertIsNone(vectors["too_short"])
        self.assertGreater(similarity("knock_quiet"), 0.99)
        self.assertGreater(similarity("knock_late"), 0.9)
        self.assertGreater(similarity("knock_faster"), similarity("grinding") + 0.2)

    @patch.dict(os.environ, DEMO_MODE="true")
    def test_reindex_restores_earlier_recordings_once(self):
        metadata = {"title": "Earlier capture", "text_content": "Knocking under load.", "source_name": "old.wav"}
        # Two earlier signature versions, with different vector sizes and one shared recording.
        first = vector_store.client.get_or_create_collection(AUDIO_COLLECTION_PREFIX)
        second = vector_store.client.get_or_create_collection(f"{AUDIO_COLLECTION_PREFIX}_v2")
        for collection in (first, second):
            self.addCleanup(vector_store.client.delete_collection, collection.name)
        first.add(ids=["audio_old", "audio_lost"], embeddings=[[1.0] * 15] * 2,
                  metadatas=[metadata, {**metadata, "source_name": "lost.wav"}])
        second.add(ids=["audio_old", "audio_newer"], embeddings=[[1.0] * 40] * 2, metadatas=[metadata] * 2)
        self.addCleanup(lambda: vector_store.audio_collection.delete(ids=["audio_old", "audio_newer"]))

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "old.wav"
            sf.write(path, 0.1 * np.random.default_rng(1).standard_normal(32000), 16000)
            self.assertEqual(reindex(Path(directory)), (2, ["lost.wav"]))
            self.assertEqual(reindex(Path(directory)), (0, ["lost.wav"]))
            result = asyncio.run(rag_pipeline.run("", str(path)))
        self.assertTrue(any("Record audio_old" in excerpt for excerpt in result["context"]))
        self.assertEqual((first.count(), second.count()), (2, 2))

    def test_mixed_equipment_only_matching_record_reaches_generator(self):
        matching = "The press operator reported knocking during startup."
        other = "The second press had its coupling replaced."
        # Legacy records without indexed IDs come back together in the broad search.
        hits = {
            "ids": [["press-b-record", "press-a-record"]],
            "documents": [[other, matching]],
            "metadatas": [[{"title": "Machine ID: Press-B"}, {"title": "Machine ID: Press-A"}]],
        }
        with (patch.object(vector_store, "query", side_effect=lambda *a, where, **kw: {} if where else hits),
              patch.object(granite_client, "generate", return_value="fixture answer") as generate):
            response = asyncio.run(rag_pipeline.run("Machine ID: Press-A. Any knocking incidents?"))

        generate.assert_called_once()
        prompt = generate.call_args.args[0]
        self.assertIn(matching, prompt)
        self.assertIn("press-a-record", prompt)
        self.assertNotIn(other, prompt)
        self.assertNotIn("press-b-record", prompt)
        primary, reference = response["context"]
        self.assertIn("Same equipment", primary)
        self.assertIn(matching, primary)
        self.assertIn("Other equipment — reference only", reference)
        self.assertIn(other, reference)

    def test_equipment_lookup_returns_evidence_without_generating(self):
        hit = {"ids": [["r1"]], "documents": [["Machine ID: SP-200. Grinding reported."]]}
        with (patch.object(vector_store, "query", return_value=hit),
              patch.object(granite_client, "generate") as generate):
            for question in ("Machine ID: SP-200", "Machine ID: SP-200. Similar past incidents?"):
                result = asyncio.run(rag_pipeline.run(question))
                self.assertIn("Describe the current symptom", result["answer"])
                self.assertIn("Record r1", result["context"][0])
            generate.assert_not_called()

    def test_search_outage_and_unreadable_audio_have_distinct_responses(self):
        with (patch.object(vector_store, "query", side_effect=RuntimeError("offline")),
              patch("ai.pipelines.rag_pipeline.audio_processor.extract_features", return_value=None),
              patch.object(granite_client, "generate") as generate):
            self.assertEqual(asyncio.run(rag_pipeline.run("Knocking"))["answer"], SEARCH_UNAVAILABLE)
            self.assertEqual(asyncio.run(rag_pipeline.run("", "bad.wav"))["answer"], AUDIO_UNREADABLE)
            generate.assert_not_called()

    def test_generation_failure_preserves_retrieved_record(self):
        hit = {"ids": [["r1"]], "documents": [["Grinding under load."]]}
        with (patch.object(vector_store, "query", return_value=hit),
              patch.object(granite_client, "generate", side_effect=[RuntimeError("offline"), " "])):
            for _ in range(2):
                result = asyncio.run(rag_pipeline.run("What about grinding?"))
                self.assertEqual(result["answer"], GENERATION_UNAVAILABLE)
                self.assertIn("Record r1", result["context"][0])

    def test_failed_voice_capture_leaves_no_searchable_record(self):
        with (patch("ai.pipelines.ingest_pipeline.audio_processor.extract_features", return_value=[1.0]),
              patch.object(vector_store, "add_documents", side_effect=RuntimeError("embedding failed")),
              patch.object(vector_store, "add_audio_features") as store_audio):
            with self.assertRaises(RuntimeError):
                asyncio.run(ingest_pipeline.run("press", "knocking", "Test", "voice", "test", "a.wav"))
            store_audio.assert_not_called()

        with (patch("ai.pipelines.ingest_pipeline.audio_processor.extract_features", return_value=[1.0]),
              patch.object(vector_store, "add_audio_features", side_effect=RuntimeError("write failed"))):
            with self.assertRaises(RuntimeError):
                asyncio.run(ingest_pipeline.run("Rollback fixture", "knocking", "Test", "voice", "test", "a.wav"))
            self.assertEqual(vector_store.collection.get(where={"title": "Rollback fixture"})["ids"], [])

    def test_missing_or_invalid_evidence(self):
        cases = [{"ids": [["x"]], "documents": [["Grinding"]], "distances": [[float("nan")]]}, {}, {"ids": [[]]}, {"ids": [["x", "y"]], "documents": [[None, " "]],
                                      "metadatas": [[None, {"title": "Press repair"}]]}]
        with patch.object(granite_client, "generate") as generate:
            for result in cases:
                with self.subTest(result=result), patch.object(vector_store, "query", return_value=result):
                    response = asyncio.run(rag_pipeline.run("Grinding sound"))
                    self.assertEqual(response["answer"], INSUFFICIENT)
                    self.assertEqual(response["context"], [])
            generate.assert_not_called()

    def test_legacy_text_when_audio_retrieval_fails(self):
        result = {"ids": [["legacy"]], "documents": [["Machine ID: SP-200. Grinding on downstroke."]]}
        with (patch("ai.pipelines.rag_pipeline.audio_processor.extract_features", return_value=[0]),
              patch.object(vector_store, "query_audio", side_effect=RuntimeError("unavailable")),
              patch.object(vector_store, "query", side_effect=lambda *a, where, **kw: {} if where else result),
              patch.object(granite_client, "generate", return_value="fixture answer")):
            for question, status in [("Grinding", "Equipment match unverified"),
                                     ("Machine ID: SP-200. Grinding under load.", "Same equipment")]:
                response = asyncio.run(rag_pipeline.run(question, "recording.wav"))
                self.assertIn(status, response["context"][0])
                self.assertEqual(response["answer"], "fixture answer")
                self.assertFalse(response["audio_match"])


if __name__ == "__main__":
    unittest.main()
