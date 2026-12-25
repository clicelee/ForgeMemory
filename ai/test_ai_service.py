import json
import os
import sys
import unittest
from unittest.mock import patch

import httpx

from ai.pipelines.stt_pipeline import STTPipeline
from ai.reindex_text import reindex
from ai.utils.granite_client import GraniteClient, OpenAICompatibleProvider, granite_client
from ai.utils.vector_store import TEXT_COLLECTION, vector_store


class TestOpenAICompatibleProvider(unittest.TestCase):
    def provider(self, answer):
        self.requests = []

        def handle(request):
            self.requests.append(request)
            return answer(json.loads(request.content))

        with patch.dict(os.environ, AI_API_KEY="test-key"):
            return OpenAICompatibleProvider("https://ai.example.test/accounts/123/ai/v1", httpx.MockTransport(handle))

    def test_generates_an_answer_with_the_configured_model(self):
        provider = self.provider(lambda body: httpx.Response(200, json={
            "choices": [{"message": {"content": f"echo: {body['messages'][0]['content']}"}}]}))
        self.assertEqual(provider.generate("Any knocking?"), "echo: Any knocking?")
        self.assertEqual(str(self.requests[0].url), "https://ai.example.test/accounts/123/ai/v1/chat/completions")
        self.assertEqual(self.requests[0].headers["authorization"], "Bearer test-key")
        self.assertIn("granite", json.loads(self.requests[0].content)["model"])

    def test_embeds_long_documents_in_batches_and_keeps_their_order(self):
        def answer(body):
            rows = [{"index": i, "embedding": [float(text)]} for i, text in enumerate(body["input"])]
            return httpx.Response(200, json={"data": rows[::-1]})

        vectors = self.provider(answer).embed([str(n) for n in range(120)])
        self.assertEqual(vectors, [[float(n)] for n in range(120)])
        self.assertEqual(len(self.requests), 3)

    def test_reports_a_used_up_quota_without_the_account_in_the_url(self):
        provider = self.provider(lambda body: httpx.Response(429, json={"errors": ["daily limit"]}))
        with self.assertRaises(RuntimeError) as failure:
            provider.generate("Any knocking?")
        self.assertIn("429", str(failure.exception))
        self.assertNotIn("123", str(failure.exception))

    def test_the_environment_selects_the_service(self):
        with patch.dict(os.environ, AI_BASE_URL="https://ai.example.test/v1", DEMO_MODE="false"):
            client = GraniteClient()
            self.assertIsInstance(client.provider, OpenAICompatibleProvider)
            self.assertEqual(client.embedding_space, "cf_baai_bge_m3")
        with patch.dict(os.environ, AI_BASE_URL="", WATSONX_API_KEY="x", DEMO_MODE="false"):
            self.assertEqual(GraniteClient().embedding_space, "")


class TestEmbeddingModelChange(unittest.TestCase):
    def test_earlier_text_is_found_again_after_reindexing(self):
        self.addCleanup(vector_store.refresh_collections)
        with patch.dict(os.environ, DEMO_MODE="true"):
            vector_store.add_documents(["Knocking under load."], [{"title": "Earlier note"}], ["text_before_change"])
        self.addCleanup(vector_store.client.get_collection(TEXT_COLLECTION).delete, ids=["text_before_change"])

        with (patch.object(GraniteClient, "embedding_space", "other_model"),
              patch.object(granite_client, "embed", side_effect=lambda texts: [[1.0, 0.0]] * len(texts))):
            vector_store.refresh_collections()
            self.addCleanup(vector_store.client.delete_collection, f"{TEXT_COLLECTION}_other_model")
            self.assertIn("text_before_change", vector_store.pending_text())
            self.assertGreaterEqual(reindex(), 1)
            self.assertEqual(reindex(), 0)
            found = vector_store.collection.get(ids=["text_before_change"])
            self.assertEqual(found["documents"], ["Knocking under load."])
            self.assertEqual(found["metadatas"], [{"title": "Earlier note"}])


class TestLightServer(unittest.TestCase):
    def test_recordings_are_accepted_without_loading_speech_recognition(self):
        with patch.dict(os.environ, LIGHT_SERVER="true"), patch.dict(sys.modules, whisper=None, torch=None):
            self.assertEqual(STTPipeline().transcribe(__file__), "")


if __name__ == "__main__":
    unittest.main()
