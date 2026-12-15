"""Rebuild the acoustic index from saved recordings after the signature format changes.

Existing IDs and metadata are kept, the previous collection is left untouched, and
recordings that are already indexed are skipped, so the command is safe to repeat.
"""
import argparse
from pathlib import Path


def reindex(audio_dir: Path) -> tuple[int, list[str]]:
    """Return the number of recordings indexed and the source names that could not be."""
    from ai.utils.audio_processor import audio_processor
    from ai.utils.vector_store import vector_store

    pending = vector_store.pending_audio_ids()
    if not pending:
        return 0, []

    records = vector_store.legacy_audio_collection().get(ids=pending, include=["metadatas"])
    indexed, skipped = 0, []
    for record_id, metadata in zip(records["ids"], records["metadatas"]):
        source = (metadata or {}).get("source_name") or ""
        # Recordings are stored flat, so ignore any directory part of the name.
        features = audio_processor.extract_features(str(audio_dir / Path(source).name)) if source else None
        if features is None:
            skipped.append(source or record_id)
            continue
        vector_store.add_audio_features([features], [metadata], [record_id])
        indexed += 1
    return indexed, skipped


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("audio_dir", type=Path, nargs="?", default=Path("static/audio"),
                        help="Directory with the saved recordings (default: static/audio)")
    args = parser.parse_args()
    if not args.audio_dir.is_dir():
        parser.error(f"Not a directory: {args.audio_dir}")
    count, missing = reindex(args.audio_dir)
    print(f"Indexed {count} recordings.")
    if missing:
        print(f"Skipped {len(missing)} without a readable file: {', '.join(missing)}")
