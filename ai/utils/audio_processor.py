import logging
import os
from functools import cached_property
from pathlib import Path
from typing import Optional

import librosa
import numpy as np
from scipy.ndimage import median_filter

logger = logging.getLogger(__name__)

PROJECTION_PATH = Path(__file__).with_name("acoustic_projection.npz")

SAMPLE_RATE = 16000
MIN_SECONDS = 1
N_FFT = 1024
HOP_LENGTH = 512
N_MELS = 40
# Frames this far below the loudest one are digital silence, not machine sound.
SILENCE_DB = 80
# Rhythm bands in Hz, from slow strokes to rapid impacts. 16 Hz is just above the frame-rate limit.
RHYTHM_EDGES = (0.2, 0.5, 1, 2, 4, 8, 16)
# Faster fluctuation, heard as roughness, needs shorter frames.
FLUTTER_HOP = 128
FLUTTER_EDGES = (12, 18, 26, 38, 50, 62)


def describe(y: np.ndarray) -> Optional[np.ndarray]:
    """Measure how a recording at SAMPLE_RATE behaves over time, independent of its volume."""
    if y.size < MIN_SECONDS * SAMPLE_RATE or not np.isfinite(y).all() or not np.any(y):
        return None

    levels = _band_levels(y, N_FFT, HOP_LENGTH)
    if levels.shape[1] < 3 or np.ptp(levels) == 0:
        return None

    blocks = (*_rhythm(levels), *_impacts(levels), _movement(levels), levels.mean(axis=1) - levels.mean(),
              _flutter(y), *_tones(y))
    # Give every block the same weight, whatever its units.
    return np.concatenate([block.ravel() / (np.linalg.norm(block) + 1e-12) for block in blocks])


def _band_levels(y: np.ndarray, n_fft: int, hop_length: int) -> np.ndarray:
    mel = librosa.feature.melspectrogram(y=y, sr=SAMPLE_RATE, n_fft=n_fft, hop_length=hop_length, n_mels=N_MELS)
    return librosa.power_to_db(_without_silence(mel), top_db=SILENCE_DB)


def _without_silence(power: np.ndarray) -> np.ndarray:
    energy = power.sum(axis=0)
    silent = energy <= energy.max() * 10 ** (-SILENCE_DB / 10)
    # Frames next to silence are only partly filled, which would look like a sudden change.
    return power[:, np.convolve(silent, np.ones(3), "same") == 0]


def _fluctuation(levels: np.ndarray, hop_length: int) -> tuple[np.ndarray, np.ndarray]:
    """Power of each band's level changes, and the rates in Hz they belong to."""
    frames = levels.shape[1]
    centered = levels - levels.mean(axis=1, keepdims=True)
    power = np.abs(np.fft.rfft(centered * np.hanning(frames), axis=1)) ** 2
    return power, np.fft.rfftfreq(frames, hop_length / SAMPLE_RATE)


def _rhythm(levels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """How strongly each band fluctuates at each rate, and the same pattern regardless of machine speed."""
    power, rate = _fluctuation(levels, HOP_LENGTH)
    strength = np.stack([power[:, (rate >= low) & (rate < high)].sum(axis=1)
                         for low, high in zip(RHYTHM_EDGES, RHYTHM_EDGES[1:])], axis=1)

    # A faster machine shifts its rhythm along a logarithmic axis. The size of the Fourier
    # transform along that axis does not change with the shift.
    log_rate = np.geomspace(0.4, 15.6, 33)
    smooth = np.stack([np.interp(log_rate, rate, np.convolve(row, np.ones(3) / 3, "same")) for row in power])
    pattern = np.sqrt(smooth * log_rate).reshape(N_MELS // 5, 5, -1).mean(axis=1)
    return np.sqrt(strength), np.abs(np.fft.rfft(pattern, n=64, axis=1))[:, :12]


def _impacts(levels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """How far short hits rise above the usual level, and how rare and sharp they are."""
    quiet, usual, loud, peak = np.percentile(levels, [5, 50, 95, 99], axis=1)
    normalized = levels - levels.mean(axis=1, keepdims=True)
    normalized /= levels.std(axis=1, keepdims=True) + 1e-6
    return (np.concatenate([loud - usual, peak - usual, usual - quiet]),
            np.concatenate([(normalized ** 3).mean(axis=1), np.log1p((normalized ** 4).mean(axis=1))]))


def _movement(levels: np.ndarray) -> np.ndarray:
    """How level changes spread across neighboring bands, such as sweeps up or down in pitch."""
    frames = levels.shape[1]
    centered = (levels - levels.mean(axis=1, keepdims=True)) * np.hanning(frames)
    power = np.abs(np.fft.fft2(centered)[:N_MELS // 2]) ** 2
    rate = np.fft.fftfreq(frames, HOP_LENGTH / SAMPLE_RATE)
    spread = (0, 1, 2, 3, 5, 8, 12, 20)
    rows = []
    for low, high in zip((0.3, 1, 2, 4, 8), (1, 2, 4, 8, 16)):
        for direction in (1, -1):
            profile = power[:, (direction * rate >= low) & (direction * rate < high)].sum(axis=1)
            rows.append([profile[a:b].sum() for a, b in zip(spread, spread[1:])])
    return np.sqrt(np.array(rows))


def _flutter(y: np.ndarray) -> np.ndarray:
    """Fluctuation too fast to count but audible as roughness, as from gears, blades and bearings."""
    power, rate = _fluctuation(_band_levels(y, 512, FLUTTER_HOP), FLUTTER_HOP)
    return np.sqrt(np.stack([power[:, (rate >= low) & (rate < high)].mean(axis=1)
                             for low, high in zip(FLUTTER_EDGES, FLUTTER_EDGES[1:])], axis=1))


def _tones(y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """How clearly steady tones, such as motor hum, stand out in each band, and at which pitches."""
    power = _without_silence(np.abs(librosa.stft(y, n_fft=8192, hop_length=2048)) ** 2)
    levels = 10 * np.log10(np.median(power, axis=1) + 1e-12)
    frequency = np.fft.rfftfreq(8192, 1 / SAMPLE_RATE)

    edges = librosa.mel_frequencies(N_MELS + 2, fmin=0, fmax=SAMPLE_RATE / 2)
    bands = [np.sort(levels[(frequency >= low) & (frequency <= high)]) for low, high in zip(edges, edges[2:])]
    clarity = np.array([[band[-3:].mean() - np.median(band) for band in bands], [band.std() for band in bands]])

    peaks = np.maximum(levels - median_filter(levels, 61), 0)
    edges = np.geomspace(40, 7800, 97)
    pitches = np.array([peaks[(frequency >= low * 0.995) & (frequency <= high * 1.005)].max()
                        for low, high in zip(edges, edges[1:])])
    return clarity, pitches


class AudioProcessor:
    @cached_property
    def projection(self) -> dict[str, np.ndarray]:
        with np.load(PROJECTION_PATH) as data:
            return {name: data[name].astype(np.float32) for name in ("mean", "scale", "matrix")}

    def extract_features(self, audio_path: str) -> Optional[np.ndarray]:
        """
        Return the acoustic fingerprint of a recording, or None if there is no usable signal.
        Changing it requires a new projection and a new audio collection in vector_store.
        """
        try:
            if not os.path.exists(audio_path):
                logger.error(f"File not found at {audio_path}")
                return None
            y, _ = librosa.load(audio_path, sr=SAMPLE_RATE)
            features = describe(y)
            return None if features is None else self.project(features)
        except Exception as e:
            logger.error(f"Error extracting audio features: {e}")
            return None

    def project(self, features: np.ndarray) -> np.ndarray:
        """Play down whatever also varies between recordings of one machine."""
        p = self.projection
        return ((features - p["mean"]) / p["scale"]) @ p["matrix"]


audio_processor = AudioProcessor()
