import unittest
from ai.pipelines.ingest_pipeline import ingest_pipeline
from ai.pipelines.rag_pipeline import rag_pipeline
from ai.utils.text_chunker import text_chunker
import os
import asyncio

class TestAIPipeline(unittest.TestCase):
    def test_text_chunker(self):
        text = "This is a long text that should be split into multiple chunks for vector storage."
        chunker = text_chunker
        chunker.chunk_size = 20
        chunker.chunk_overlap = 5
        chunks = chunker.chunk_text(text)
        self.assertTrue(len(chunks) > 1)
        self.assertIn("This is a long text", chunks[0])

    def test_ingest_and_rag_mock(self):
        # Set DEMO_MODE to True for testing without API keys
        os.environ["DEMO_MODE"] = "true"
        
        async def run_test():
            # Test Ingest
            ingest_result = await ingest_pipeline.run(
                title="Test Knowledge",
                content="IBM Granite is a powerful LLM.",
                source_type="text",
                source_name="test"
            )
            self.assertEqual(ingest_result["status"], "ingested")

            # Test RAG
            rag_result = await rag_pipeline.run("What is IBM Granite?")
            self.assertIn("answer", rag_result)
            self.assertTrue(len(rag_result["context"]) >= 0)

        asyncio.run(run_test())

if __name__ == "__main__":
    unittest.main()
