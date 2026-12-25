import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from fastapi import UploadFile
from starlette.datastructures import Headers

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api import ingest
from app.core.database import Base
from app.models.db_models import Knowledge
from app.services import sample_data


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

    async def test_recording_without_speech_or_notes_is_still_saved(self):
        attachment = UploadFile(BytesIO(b"sample"), filename="machine.wav",
                                headers=Headers({"content-type": "audio/wav"}))
        with (tempfile.TemporaryDirectory() as directory,
              patch.object(ingest, "AUDIO_DIR", directory),
              patch.object(ingest.file_service, "parse_file", new_callable=AsyncMock, return_value=""),
              patch.object(ingest.ai_service, "ingest_data", new_callable=AsyncMock, return_value={}) as index,
              patch.object(ingest, "_persist_knowledge", return_value=Mock(id=1, title="Press noise"))):
            await ingest.ingest_knowledge("Press noise", "Maintenance", None, attachment, Mock())
            self.assertEqual(index.await_args.kwargs["content"], ingest.NO_SPEECH)


class TestSampleRecords(unittest.TestCase):
    def test_an_empty_library_is_filled_once_even_if_indexing_fails(self):
        engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
        Base.metadata.create_all(engine)
        sessions = sessionmaker(bind=engine)
        recordings = Path(sample_data.__file__).parents[2] / "static" / "audio"
        failing = AsyncMock(side_effect=[RuntimeError("AI service answered 429")] + [{}] * 3)
        with (patch.object(sample_data, "SessionLocal", sessions),
              patch.object(sample_data.ai_service, "ingest_data", failing)):
            sample_data.fill_empty_library()
            sample_data.fill_empty_library()
        self.assertEqual(failing.await_count, len(sample_data.SAMPLES))
        with sessions() as db:
            saved = db.query(Knowledge).all()
        self.assertEqual([k.title for k in saved], [s["title"] for s in sample_data.SAMPLES])
        for record in saved:
            if record.source_type == "voice":
                self.assertTrue((recordings / record.source_name).is_file(), record.source_name)
