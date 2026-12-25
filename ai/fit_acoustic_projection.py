"""Fit the projection behind the acoustic fingerprint from the MIMII subset.

Two recordings of one machine differ in speed, microphone, room and noise. The fit measures
these differences, including simulated ones, and scales them down, so that what remains
tells machines apart. It uses machine IDs only, never fault labels.
"""
import argparse
import csv
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import librosa
import numpy as np
from scipy.signal import fftconvolve

from ai.utils.audio_processor import PROJECTION_PATH, SAMPLE_RATE, describe

VARIATIONS = 12
VARIATION_WEIGHT = 0.35
SHRINKAGE = 0.3


def add_noise(y: np.ndarray, noise: np.ndarray, snr: float) -> np.ndarray:
    noise = np.resize(noise, y.size)
    return y + noise * np.linalg.norm(y) / (np.linalg.norm(noise) + 1e-12) * 10 ** (-snr / 20)


def vary(y: np.ndarray, neighbor: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Return the same machine as if it were recorded on another occasion."""
    if rng.random() < 0.6:
        speed = np.exp(rng.uniform(np.log(0.65), np.log(1.5)))
        if rng.random() < 0.6:  # only the rhythm changes, as when a loose part keeps its ring
            y = librosa.effects.time_stretch(y, rate=speed)
        else:
            y = librosa.resample(y, orig_sr=int(SAMPLE_RATE * speed), target_sr=SAMPLE_RATE)
    length = int(rng.uniform(3, 10) * SAMPLE_RATE)
    start = rng.integers(0, max(1, y.size - length))
    y = y[start:start + length]
    if rng.random() < 0.6:  # another microphone
        spectrum = np.fft.rfft(y)
        frequency = np.fft.rfftfreq(y.size, 1 / SAMPLE_RATE)
        points = np.geomspace(80, SAMPLE_RATE / 2, 7)
        gain = np.interp(np.log(frequency + 1), np.log(points), rng.normal(0, 4, points.size))
        y = np.fft.irfft(spectrum * 10 ** (gain / 20), y.size)
    if rng.random() < 0.5:  # another place in the room
        time = np.arange(int(0.4 * SAMPLE_RATE)) / SAMPLE_RATE
        echo = rng.standard_normal(time.size) * np.exp(-6.9 * time / 0.4)
        echo *= 0.7 / np.linalg.norm(echo)
        echo[0] += 1
        y = fftconvolve(y, echo)[:y.size]
    background = rng.random()
    if background < 0.55:  # hiss or rumble
        noise = rng.standard_normal(y.size)
        if background < 0.25:
            frequency = np.fft.rfftfreq(y.size, 1 / SAMPLE_RATE)
            noise = np.fft.irfft(np.fft.rfft(noise) / np.sqrt(np.maximum(frequency, 20)), y.size)
        y = add_noise(y, noise, rng.uniform(0, 25))
    elif background < 0.8:  # another machine running nearby
        y = add_noise(y, neighbor, rng.uniform(3, 20))
    return y.astype(np.float32)


def describe_variations(path: Path, neighbors: list[Path], seed: int) -> np.ndarray:
    """Describe one recording followed by its variations."""
    y, _ = librosa.load(path, sr=SAMPLE_RATE)
    rng = np.random.default_rng(seed)
    rows = [describe(y)]
    for neighbor in rng.choice(np.array(neighbors, dtype=str), VARIATIONS):
        rows.append(describe(vary(y, librosa.load(neighbor, sr=SAMPLE_RATE)[0], rng)))
    if any(row is None for row in rows):
        raise ValueError(f"Unreadable audio: {path}")
    return np.stack(rows)


def fit(samples: np.ndarray, machines: np.ndarray) -> dict[str, np.ndarray]:
    """Fit from an array of recordings x (original + variations) x features."""
    originals = samples[:, 0]
    mean = originals.mean(axis=0)
    scale = originals.std(axis=0) + 1e-2 * originals.std()
    normalized = (samples - mean) / scale

    groups = [normalized[machines == machine, 0] for machine in np.unique(machines)]
    repeats = np.concatenate([group - group.mean(axis=0) for group in groups])
    changes = (normalized[:, 1:] - normalized[:, :1]).reshape(-1, samples.shape[-1])
    covariance = repeats.T @ repeats / len(repeats) + VARIATION_WEIGHT * changes.T @ changes / len(changes)
    covariance += SHRINKAGE * np.trace(covariance) / len(covariance) * np.eye(len(covariance))
    values, vectors = np.linalg.eigh(covariance)
    return {"mean": mean, "scale": scale, "matrix": vectors / np.sqrt(values)}


def load_samples(root: Path) -> tuple[np.ndarray, list[dict]]:
    with (root / "metadata.csv").open() as manifest:
        records = [r for r in csv.DictReader(manifest) if r["classification_included"] == "True"]
    # Neighbors share the machine ID number, so leaving one number out leaves out everything heard with it.
    neighbors = [[root / other["file_path"] for other in records
                  if other["machine_id"] == r["machine_id"] and other["machine_type"] != r["machine_type"]]
                 for r in records]
    os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    with ProcessPoolExecutor() as pool:
        rows = pool.map(describe_variations, [root / r["file_path"] for r in records], neighbors,
                        range(len(records)), chunksize=4)
        return np.stack(list(rows)), records


def machine_names(records: list[dict]) -> np.ndarray:
    return np.array([f"{r['machine_type']}/{r['machine_id']}" for r in records])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dataset", type=Path, help="MIMII subset with metadata.csv and audio/")
    parser.add_argument("--output", type=Path, default=PROJECTION_PATH)
    args = parser.parse_args()
    samples, records = load_samples(args.dataset)
    projection = fit(samples, machine_names(records))
    np.savez_compressed(args.output, **{name: value.astype(np.float16) for name, value in projection.items()})
    print(f"Fitted {samples.shape[-1]} features on {len(records)} recordings: {args.output}")
