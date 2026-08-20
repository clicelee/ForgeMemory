import librosa
import logging
import numpy as np
import os
from typing import Optional

logger = logging.getLogger(__name__)

class AudioProcessor:
    def __init__(self, sr: int = 22050):
        self.sr = sr

    def extract_features(self, audio_path: str) -> Optional[np.ndarray]:
        """
        Extracts MFCC, Spectral Centroid, and RMS Energy from an audio file.
        Returns a flattened feature vector.
        """
        try:
            if not os.path.exists(audio_path):
                logger.error(f"File not found at {audio_path}")
                return None

            # 1. Load audio
            y, sr = librosa.load(audio_path, sr=self.sr)

            if not y.size or not np.isfinite(y).all() or not np.any(y):
                return None

            # 2. Extract features
            # MFCC: Mel-frequency cepstral coefficients
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            
            # Spectral Centroid: Timbre (brightness/sharpness)
            spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
            
            # RMS Energy: Volume variation
            rms = librosa.feature.rms(y=y)

            # 3. Aggregate (mean) and concatenate into a single vector
            features = np.concatenate([
                mfcc.mean(axis=1),
                spectral_centroid.mean(axis=1),
                rms.mean(axis=1)
            ])
            
            return features
        except Exception as e:
            logger.error(f"Error extracting audio features: {e}")
            return None

audio_processor = AudioProcessor()
