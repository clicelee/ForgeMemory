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

REFERENCE_ID = "id_00"
DEVELOPMENT_IDS = ("id_02",)
HELD_OUT_IDS = ("id_04", "id_06")


def load_manifest(root: Path) -> list[dict]:
    with (root / "metadata.csv").open() as manifest:
        records = list(csv.DictReader(manifest))
    hashes = set()
    for row in records:
        digest = hashlib.sha256((root / row["file_path"]).read_bytes()).hexdigest()
        if digest != row["sha256"] or digest in hashes:
            raise ValueError(f"Invalid checksum or duplicate: {row['file_path']}")
        hashes.add(digest)
    return records


async def first_match_is_same_type(path: Path, machine_type: str) -> bool:
    from ai.pipelines.rag_pipeline import rag_pipeline

    # The query carries neither a machine identifier nor a class label.
    result = await rag_pipeline.run("", str(path))
    if not result["audio_match"] or "machine ID" not in result["answer"]:
        raise RuntimeError(f"Missing retrieval or equipment clarification for {path}")
    return f"source_name: audio/{machine_type}/" in result["context"][0]


def perturbations(path: Path, rng) -> tuple[dict, int]:
    import soundfile as sf

    signal, rate = sf.read(path)
    noise = rng.standard_normal(signal.shape)
    # Scale white noise to 10 dB SNR. Keep PCM in range without clipping.
    noise *= np.linalg.norm(signal) / (np.linalg.norm(noise) * np.sqrt(10))
    noisy = signal + noise
    return {
        "half volume": signal * 0.5,
        "10 dB white noise": noisy / max(1.0, abs(noisy).max()),
        "0.5 s silent lead-in": np.concatenate([np.zeros(rate // 2), signal]),
    }, rate


async def evaluate_machine_type(root: Path, records: list[dict], query_ids: tuple, stress_dir: Path | None):
    """Index one machine ID per type and check the first result for recordings of other IDs."""
    from ai.pipelines.ingest_pipeline import ingest_pipeline

    normal = [r for r in records if r["classification_included"] == "True"]
    gallery = [r for r in normal if r["machine_id"] == REFERENCE_ID]
    queries = [r for r in normal if r["machine_id"] in query_ids]
    if len(gallery) != 40 or len(queries) != 40 * len(query_ids):
        raise ValueError("Expected the pinned MIMII course manifest with 40 files per machine ID")

    for r in gallery:
        result = await ingest_pipeline.run(
            r["recording_id"], "Normal operating sound in the MIMII dataset.",
            "Evaluation", "voice", r["file_path"], str(root / r["file_path"])
        )
        if not result["audio_ingested"]:
            raise RuntimeError(f"Failed to index {r['file_path']}")

    correct, counts, stress_correct = Counter(), Counter(), Counter()
    rng = np.random.default_rng(2026)
    for r in queries:
        path, kind = root / r["file_path"], r["machine_type"]
        counts[kind] += 1
        correct[kind] += await first_match_is_same_type(path, kind)
        if stress_dir is not None:
            import soundfile as sf

            variants, rate = perturbations(path, rng)
            for label, signal in variants.items():
                probe = stress_dir / "probe.wav"
                sf.write(probe, signal, rate)
                stress_correct[label] += await first_match_is_same_type(probe, kind)

    print(f"First candidate from the same machine type, queries from {', '.join(query_ids)}")
    for kind in sorted(counts):
        print(f"{kind}: {correct[kind]}/{counts[kind]}")
    print(f"Total: {sum(correct.values())}/{len(queries)}")
    print(f"All {len(queries)} audio-only answers requested equipment context.")
    for label, hits in stress_correct.items():
        print(f"{label}: {hits}/{len(queries)} same machine type, all requested equipment context.")


def unit_vectors(root: Path, records: list[dict]) -> np.ndarray:
    from ai.utils.audio_processor import audio_processor

    vectors = []
    for r in records:
        vector = audio_processor.extract_features(str(root / r["file_path"]))
        if vector is None:
            raise ValueError(f"Unreadable audio: {r['file_path']}")
        vectors.append(vector / np.linalg.norm(vector))
    return np.stack(vectors)


def evaluate_same_machine(root: Path, records: list[dict], query_ids: tuple):
    """Check whether the nearest other recording comes from the same physical machine."""
    clips = [r for r in records if r["classification_included"] == "True" and r["machine_id"] in query_ids]
    vectors = unit_vectors(root, clips)
    machine = np.array([f"{r['machine_type']}/{r['machine_id']}" for r in clips])
    position = np.array([int(Path(r["file_path"]).stem) for r in clips])
    same = machine[:, None] == machine[None]
    print(f"Nearest other recording from the same machine, {len(set(machine))} machines from {', '.join(query_ids)}")
    # Clips are 10 s segments. Neighboring segments can match on shared background sound alone.
    for gap in (0, 50):
        similarity = vectors @ vectors.T
        similarity[same & (abs(position[:, None] - position[None]) <= gap)] = -np.inf
        hits = (machine[similarity.argmax(axis=1)] == machine).sum()
        label = f"excluding its own segments within {gap} positions" if gap else "all other recordings"
        print(f"{label}: {hits}/{len(clips)}")


def evaluate_condition(root: Path, records: list[dict]):
    """Within one known fan, measure whether the nearest sound has the same condition."""
    clips = sorted((r for r in records if r["anomaly_included"] == "True"), key=lambda r: r["recording_id"])
    vectors = unit_vectors(root, clips)
    similarity = vectors @ vectors.T
    np.fill_diagonal(similarity, -np.inf)
    condition = np.array([r["condition"] for r in clips])
    normal, anomaly = np.flatnonzero(condition == "normal"), np.flatnonzero(condition == "anomaly")
    if len(normal) != 50 or len(anomaly) != 20:
        raise ValueError("Expected 50 normal and 20 anomalous clips of fan id_06")

    def hits(probes, gallery):
        nearest = gallery[similarity[np.ix_(probes, gallery)].argmax(axis=1)]
        return condition[nearest] == condition[probes]

    print("Same condition for recordings of fan id_06")
    gallery = np.concatenate([normal[:20:2], anomaly[::2]])
    for label, probes in (("normal", normal[1:20:2]), ("anomaly", anomaly[1::2])):
        print(f"{label}, fixed split: {hits(probes, gallery).sum()}/10")

    # Ten probes are too few to compare signatures. Average balanced draws over all 70 clips.
    rng = np.random.default_rng(2026)
    rates = []
    for _ in range(500):
        drawn = rng.choice(normal, len(anomaly), replace=False)
        pool = np.concatenate([drawn, anomaly])
        rates.append([hits(drawn, pool).mean(), hits(anomaly, pool).mean()])
    rates = np.mean(rates, axis=0)
    print(f"all clips, leave one out: normal {rates[0]:.0%}, anomaly {rates[1]:.0%}, balanced {rates.mean():.0%}")


async def evaluate(root: Path, stress_dir: Path | None, development: bool):
    records = load_manifest(root)
    query_ids = DEVELOPMENT_IDS if development else HELD_OUT_IDS
    await evaluate_machine_type(root, records, query_ids, stress_dir)
    evaluate_same_machine(root, records, query_ids)
    if not development:
        evaluate_condition(root, records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--stress", action="store_true",
                        help="Repeat queries at half volume, with 10 dB white noise and after a silent lead-in")
    parser.add_argument("--development", action="store_true",
                        help="Query ID 02 only. Use this while changing features, so IDs 04 and 06 stay held out")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as database:
        os.environ.update(DEMO_MODE="true", CHROMA_HOST="", CHROMA_PERSIST_DIR=database)
        asyncio.run(evaluate(args.dataset, Path(database) if args.stress else None, args.development))
