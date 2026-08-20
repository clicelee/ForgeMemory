"""Evaluate acoustic retrieval using the WSU mono MIMII subset in an isolated store."""
import argparse
import asyncio
import csv
import hashlib
import os
import tempfile
from collections import Counter
from pathlib import Path

import numpy as np


async def evaluate(root: Path, stress_dir: Path | None):
    from ai.pipelines.ingest_pipeline import ingest_pipeline
    from ai.pipelines.rag_pipeline import rag_pipeline

    with (root / "metadata.csv").open() as manifest:
        records = list(csv.DictReader(manifest))
    hashes = set()
    for row in records:
        digest = hashlib.sha256((root / row["file_path"]).read_bytes()).hexdigest()
        if digest != row["sha256"] or digest in hashes:
            raise ValueError(f"Invalid checksum or duplicate: {row['file_path']}")
        hashes.add(digest)

    normal = [r for r in records if r["classification_included"] == "True"]
    gallery = [r for r in normal if r["machine_id"] == "id_00"]
    queries = [r for r in normal if r["machine_id"] in ("id_04", "id_06")]
    if len(gallery) != 40 or len(queries) != 80:
        raise ValueError("Expected the pinned MIMII course manifest with 40 gallery and 80 test files")

    for r in gallery:
        result = await ingest_pipeline.run(
            r["recording_id"], "Normal operating sound in the MIMII dataset.",
            "Evaluation", "voice", r["file_path"], str(root / r["file_path"])
        )
        if not result["audio_ingested"]:
            raise RuntimeError(f"Failed to index {r['file_path']}")

    # The query carries neither a machine identifier nor a class label.
    correct, counts = Counter(), Counter()
    stress_correct = Counter()
    rng = np.random.default_rng(2026)
    for r in queries:
        result = await rag_pipeline.run("", str(root / r["file_path"]))
        if not result["audio_match"] or "machine ID" not in result["answer"]:
            raise RuntimeError(f"Missing retrieval or equipment clarification for {r['file_path']}")
        first = result["context"][0]
        kind = r["machine_type"]
        counts[kind] += 1
        correct[kind] += f"source_name: audio/{kind}/" in first
        if stress_dir is not None:
            import soundfile as sf

            signal, rate = sf.read(root / r["file_path"])
            noise = rng.standard_normal(signal.shape)
            # Scale white noise to 10 dB SNR. Keep PCM in range without clipping.
            noise *= np.linalg.norm(signal) / (np.linalg.norm(noise) * np.sqrt(10))
            noisy = signal + noise
            for label, transformed in (("half volume", signal * 0.5),
                                       ("10 dB white noise", noisy / max(1.0, abs(noisy).max()))):
                probe = stress_dir / "probe.wav"
                sf.write(probe, transformed, rate)
                reply = await rag_pipeline.run("", str(probe))
                if not reply["audio_match"] or "machine ID" not in reply["answer"]:
                    raise RuntimeError(f"Missing equipment clarification for {label}")
                stress_correct[label] += f"source_name: audio/{kind}/" in reply["context"][0]
    print("First candidate from the same machine type, tested on held-out asset IDs")
    for kind in sorted(counts):
        print(f"{kind}: {correct[kind]}/{counts[kind]}")
    print(f"Total: {sum(correct.values())}/{sum(counts.values())}")
    print(f"All {len(queries)} audio-only answers requested equipment context.")
    for label, hits in stress_correct.items():
        print(f"{label}: {hits}/{len(queries)} same machine type, all requested equipment context.")

    # Within one known fan, measure whether nearest sound retrieves the same condition.
    # Compare exact cosine distances in this separate 20-record gallery.
    from ai.utils.audio_processor import audio_processor
    gallery_vectors, gallery_labels, probes = [], [], []
    for condition in ("normal", "anomaly"):
        clips = sorted(
            (r for r in records if r["anomaly_included"] == "True" and r["condition"] == condition),
            key=lambda r: r["recording_id"],
        )[:20]
        if len(clips) != 20:
            raise ValueError(f"Expected 20 fan clips for {condition}")
        for index, clip in enumerate(clips):
            vector = audio_processor.extract_features(str(root / clip["file_path"]))
            if vector is None:
                raise ValueError(f"Unreadable audio: {clip['file_path']}")
            unit = vector / np.linalg.norm(vector)
            if index % 2 == 0:
                gallery_vectors.append(unit)
                gallery_labels.append(condition)
            else:
                probes.append((condition, unit))
    gallery_matrix = np.stack(gallery_vectors)
    correct = Counter()
    for condition, unit in probes:
        nearest = (gallery_matrix @ unit).argmax()
        correct[condition] += gallery_labels[nearest] == condition
    print("Same condition for held-out recordings of fan id_06")
    for condition in ("normal", "anomaly"):
        print(f"{condition}: {correct[condition]}/10")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--stress", action="store_true", help="Repeat queries at half volume and with 10 dB white noise")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as database:
        os.environ.update(DEMO_MODE="true", CHROMA_HOST="", CHROMA_PERSIST_DIR=database)
        asyncio.run(evaluate(args.dataset, Path(database) if args.stress else None))
