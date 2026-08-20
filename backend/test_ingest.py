import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from fastapi import UploadFile
from starlette.datastructures import Headers

from app.api import ingest


class TestCapture(unittest.IsolatedAsyncioTestCase):
    async def test_field_notes_and_file_text_are_both_indexed_and_saved(self):
        notes = "Machine ID: Press-A\nVerification result and evidence: Unconfirmed"
        attachment = UploadFile(
            BytesIO(b"Knocking during startup."),
            filename="shift.txt",
            headers=Headers({"content-type": "text/plain"}),
        )
        with (patch.object(ingest.ai_service, "ingest_data", new_callable=AsyncMock) as index,
              patch.object(ingest, "_persist_knowledge", return_value=Mock(id=1, title="Press noise")) as save):
            index.return_value = {}
            await ingest.ingest_knowledge("Press noise", "Maintenance", notes, attachment, Mock())

        stored = save.call_args.kwargs["content"]
        self.assertIn(notes, stored)
        self.assertIn("Knocking during startup.", stored)
        self.assertEqual(index.await_args.kwargs["content"], stored)

    async def test_generic_upload_indexes_saved_audio(self):
        attachment = UploadFile(BytesIO(b"sample"), filename="machine.wav",
                                headers=Headers({"content-type": "audio/wav"}))
        with (tempfile.TemporaryDirectory() as directory,
              patch.object(ingest, "AUDIO_DIR", directory),
              patch.object(ingest.file_service, "parse_file", new_callable=AsyncMock, return_value="Knocking"),
              patch.object(ingest.ai_service, "ingest_data", new_callable=AsyncMock, return_value={}) as index,
              patch.object(ingest, "_persist_knowledge", return_value=Mock(id=1, title="Press noise"))):
            await ingest.ingest_knowledge("Press noise", "Maintenance", "Shift note", attachment, Mock())
            args = index.await_args.kwargs
            self.assertEqual(args["source_type"], "voice")
            self.assertEqual(Path(args["audio_path"]).read_bytes(), b"sample")
