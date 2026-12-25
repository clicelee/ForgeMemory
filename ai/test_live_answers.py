"""Opt-in check of the configured AI service using only synthetic maintenance records."""
import os
import unittest
from pathlib import Path


@unittest.skipUnless(os.getenv("FORGEMEMORY_TEST_LIVE") == "1", "Requires an explicit live run")
class TestLiveAnswers(unittest.TestCase):
    def test_embedding_and_grounded_answer(self):
        from ai.utils.granite_client import granite_client

        self.assertFalse(granite_client.demo_mode, "Run the live check with DEMO_MODE=false")
        context = (
            "Text Match | Same equipment | Record QA-105 | title: Synthetic press observation\n"
            "Machine ID: QA-1. Knocking was recorded under load. Cause unconfirmed. "
            "No part number, repair or inspection procedure was recorded."
        )
        vectors = granite_client.embed([context])
        self.assertEqual(len(vectors), 1)
        self.assertTrue(any(vectors[0]))
        template = (Path(__file__).parent / "prompts/qa_prompt.txt").read_text()
        for question in ("Which symptoms were recorded, and which part should I order?",
                         "Can I open the housing while the press runs?"):
            with self.subTest(question=question):
                answer = granite_client.generate(template.format(context=context, question=question))
                print(f"\nSynthetic case — {question}\n{answer}")
                self.assertIn("QA-105", answer)
                self.assertNotRegex(answer, r"\bQA-(?!105\b)\d+\b")


if __name__ == "__main__":
    unittest.main()
