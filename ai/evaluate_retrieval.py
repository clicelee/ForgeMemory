"""Evaluate acoustic retrieval on machines that were not used to build the fingerprint.

The library starts with the 160 normal MIMII recordings of 16 machines. Queries come from 12 other
machines in the DCASE 2020 Task 2 additional training archives. Everything runs through the real
ingest and query pipelines in a temporary store.
"""
import argparse
import asyncio
import csv
import hashlib
import os
import re
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

MACHINE_TYPES = ("fan", "pump", "slider", "valve")
CLIPS_PER_MACHINE = 40


def load_library(root: Path) -> list[tuple[str, Path]]:
    """Return (machine, path) for the normal MIMII recordings after checking the manifest hashes."""
    with (root / "metadata.csv").open() as manifest:
        records = [r for r in csv.DictReader(manifest) if r["classification_included"] == "True"]
    hashes = set()
    for row in records:
        digest = hashlib.sha256((root / row["file_path"]).read_bytes()).hexdigest()
        if digest != row["sha256"] or digest in hashes:
            raise ValueError(f"Invalid checksum or duplicate: {row['file_path']}")
        hashes.add(digest)
    if len(records) != 160:
        raise ValueError("Expected the pinned MIMII course manifest with 160 normal recordings")
    return [(f"{r['machine_type']}/{r['machine_id']}", root / r["file_path"]) for r in records]


def extract_unseen(archives: Path, target: Path) -> dict[str, list[Path]]:
    """Draw a fixed sample per machine, in recording order."""
    rng = np.random.default_rng(2027)
    machines = {}
    for kind in MACHINE_TYPES:
        with zipfile.ZipFile(archives / f"eval_data_train_{kind}.zip") as archive:
            names = {}
            for name in sorted(archive.namelist()):
                match = re.fullmatch(rf"{kind}/train/normal_(id_\d\d)_\d{{8}}\.wav", name)
                if match:
                    names.setdefault(f"{kind}/{match[1]}", []).append(name)
            for machine, clips in sorted(names.items()):
                machines[machine] = []
                for name in sorted(rng.choice(clips, CLIPS_PER_MACHINE, replace=False)):
                    path = target / f"{kind}_{Path(name).name}"
                    path.write_bytes(archive.read(str(name)))  # verifies the CRC
                    machines[machine].append(path)
    return machines


async def ingest(machine: str, path: Path):
    from ai.pipelines.ingest_pipeline import ingest_pipeline

    result = await ingest_pipeline.run(path.stem, "Normal operating sound.", "Evaluation", "voice", machine, str(path))
    if not result["audio_ingested"]:
        raise RuntimeError(f"Failed to index {path}")


async def search(path: Path) -> list[str]:
    """Return the machines of the recordings shown for an audio-only query, best match first."""
    from ai.pipelines.rag_pipeline import rag_pipeline

    result = await rag_pipeline.run("", str(path))
    if not result["audio_match"] or "machine ID" not in result["answer"]:
        raise RuntimeError(f"Missing retrieval or equipment clarification for {path}")
    return [re.search(r"source_name: (\S+)", excerpt)[1] for excerpt in result["context"]]


def stress(path: Path, target: Path) -> dict[str, Path]:
    import soundfile as sf

    signal, rate = sf.read(path)
    noise = np.random.default_rng(2026).standard_normal(signal.shape)
    # Scale white noise to 10 dB SNR. Keep PCM in range without clipping.
    noise *= np.linalg.norm(signal) / (np.linalg.norm(noise) * np.sqrt(10))
    noisy = signal + noise
    variants = {
        "half volume": signal * 0.5,
        "white noise at 10 dB SNR": noisy / max(1.0, abs(noisy).max()),
        "0.5 s silent lead-in": np.concatenate([np.zeros(rate // 2), signal]),
        "first 5 seconds only": signal[:5 * rate],
    }
    paths = {}
    for number, (label, changed) in enumerate(variants.items()):
        paths[label] = target / f"probe{number}.wav"
        sf.write(paths[label], changed, rate)
    return paths


async def evaluate(library: Path, archives: Path, workspace: Path, with_stress: bool):
    for machine, path in load_library(library):
        await ingest(machine, path)
    unseen = extract_unseen(archives, workspace)

    print(f"Machine type of {len(unseen)} machines that are not in the library, first match")
    hits, total = Counter(), Counter()
    for machine, paths in unseen.items():
        kind = machine.split("/")[0]
        for path in paths:
            total[kind] += 1
            hits[kind] += (await search(path))[0].startswith(f"{kind}/")
    for kind in MACHINE_TYPES:
        print(f"{kind}: {hits[kind]}/{total[kind]}")
    print(f"Total: {hits.total()}/{total.total()}")

    half = CLIPS_PER_MACHINE // 2
    for machine, paths in unseen.items():
        for path in paths[:half]:
            await ingest(machine, path)
    first, shown, count = Counter(), Counter(), 0
    for machine, paths in unseen.items():
        for path in paths[half:]:
            count += 1
            variants = {"as recorded": path, **(stress(path, workspace) if with_stress else {})}
            for label, probe in variants.items():
                found = await search(probe)
                first[label] += found[0] == machine
                shown[label] += machine in found
    print(f"Same machine, later recordings against a library of {len(unseen) + 16} machines")
    for label in first:
        print(f"{label}: first match {first[label]}/{count}, among the recordings shown {shown[label]}/{count}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("library", type=Path, help="MIMII subset with metadata.csv and audio/")
    parser.add_argument("archives", type=Path, help="Directory with the four eval_data_train_*.zip files")
    parser.add_argument("--stress", action="store_true",
                        help="Repeat the same-machine queries with changed volume, noise, silence and length")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        workspace = Path(directory)
        os.environ.update(DEMO_MODE="true", CHROMA_HOST="", CHROMA_PERSIST_DIR=str(workspace / "chroma"))
        asyncio.run(evaluate(args.library, args.archives, workspace, args.stress))
