import logging
import os
from typing import Optional

import librosa
import numpy as np

logger = logging.getLogger(__name__)

N_FFT = 1024
HOP_LENGTH = 512
N_MELS = 40
# Frames this far below the loudest one are digital silence, not machine sound.
SILENCE_DB = 80


class AudioProcessor:
    def __init__(self, sr: int = 16000):
        self.sr = sr

    def extract_features(self, audio_path: str) -> Optional[np.ndarray]:
        """
        Return the acoustic signature of a recording: how strongly each mel band
        fluctuates over time, in dB. Returns None if there is no usable signal.

        Recording volume only shifts every band by a constant, so it cancels out.
        Changing the signature requires a new audio collection in vector_store.
        """
        try:
            if not os.path.exists(audio_path):
                logger.error(f"File not found at {audio_path}")
                return None

            y, sr = librosa.load(audio_path, sr=self.sr)
            if not y.size or not np.isfinite(y).all() or not np.any(y):
                return None

            mel = librosa.feature.melspectrogram(
                y=y, sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH, n_mels=N_MELS
            )
            # A silent lead-in would otherwise outweigh the machine's own fluctuation.
            energy = mel.sum(axis=0)
            mel = mel[:, energy > energy.max() * 10 ** (-SILENCE_DB / 10)]

            signature = librosa.power_to_db(mel, top_db=SILENCE_DB).std(axis=1)
            # Cosine distance is undefined for a zero vector (e.g. a single frame).
            return signature if np.any(signature) else None
        except Exception as e:
            logger.error(f"Error extracting audio features: {e}")
            return None


audio_processor = AudioProcessor()
