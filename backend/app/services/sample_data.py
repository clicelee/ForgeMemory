"""Sample records for servers that lose their storage on every restart."""
import asyncio
import logging
import os

from app.core.database import SessionLocal
from app.models.db_models import Knowledge
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)

AUDIO_DIR = os.path.join("static", "audio")

# The first three come from mock_data/demo_scenarios.md.
SAMPLES = [
    {
        "title": "Press Machine Grinding Noise",
        "category": "Maintenance",
        "content": (
            "Machine ID: SP-200\n"
            "If the machine makes this high-pitched grinding sound, it's usually bearing wear. Don't run it any "
            "longer or you'll damage the shaft. First, check bolt 3 on the main housing. If it's loose, the bearing "
            "might still be okay. If it's tight, the bearing is shot and needs replacing.\n\n"
            "Sample record for the demo."
        ),
        "recording": "bearing_wear_high.wav",
    },
    {
        "title": "Conveyor Assembly Knocking",
        "category": "Maintenance",
        "content": (
            "Machine ID: CV-3\n"
            "If you hear this rhythmic clanking, it means the primary mounting bolts on the conveyor chassis have "
            "vibrated loose. Stop the line immediately. Use a torque wrench set to 45 ft-lbs. DO NOT use an impact "
            "driver or you will strip the threads on the aluminum housing. Tighten bolts 1 through 4 in a star "
            "pattern.\n\nSample record for the demo."
        ),
        "recording": "loose_bolt_knocking2.wav",
    },
    {
        "title": "Line 4 Press Hydraulic Leak",
        "category": "Safety",
        "content": (
            "Machine ID: PR-4\n"
            "I noticed some fluid pooling near the base of the Line 4 press. It wasn't the main hose, just a loose "
            "fitting on the return line. If you see this again, don't over-tighten it with a power tool; you'll strip "
            "the threads. Just use a standard 14mm wrench and give it a quarter turn. Also, make sure the pressure "
            "gauge is showing below 40 PSI before you touch it.\n\nSample record for the demo."
        ),
        "recording": None,
    },
    {
        "title": "Motor in Normal Operation",
        "category": "Operations",
        "content": (
            "Machine ID: MT-1\n"
            "Reference recording of the motor running normally. Compare new recordings with this one.\n\n"
            "Sample record for the demo."
        ),
        "recording": "normal_motor.wav",
    },
]


def fill_empty_library():
    """Save the samples if there are no records yet, then index them one by one."""
    with SessionLocal() as db:
        if db.query(Knowledge).first() is not None:
            return
        db.add_all([
            Knowledge(title=s["title"], content=s["content"], category=s["category"],
                      source_type="voice" if s["recording"] else "text",
                      source_name=s["recording"] or "manual_input")
            for s in SAMPLES
        ])
        db.commit()

    for sample in SAMPLES:
        recording = sample["recording"]
        try:
            asyncio.run(ai_service.ingest_data(
                title=sample["title"],
                content=sample["content"],
                category=sample["category"],
                source_type="voice" if recording else "text",
                source_name=recording or "manual_input",
                audio_path=os.path.join(AUDIO_DIR, recording) if recording else None,
            ))
        except Exception as e:
            # The record stays in the library. Only search misses it.
            logger.warning("Could not index the sample %r: %s", sample["title"], e)
    logger.info("Sample records are ready")
