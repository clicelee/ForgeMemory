import os


class STTPipeline:
    def __init__(self):
        self.model_size = os.getenv("WHISPER_MODEL_SIZE", "base")
        self._model = None

    @property
    def enabled(self) -> bool:
        # Whisper needs more memory than a small server has.
        return os.getenv("LIGHT_SERVER", "").lower() != "true"

    @property
    def model(self):
        if self._model is None:
            # Loaded on first use, because these packages alone take about 200 MB of memory.
            import torch
            import whisper

            device = "cuda" if torch.cuda.is_available() else "cpu"
            self._model = whisper.load_model(self.model_size, device=device)
        return self._model

    def transcribe(self, audio_path: str) -> str:
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        if not self.enabled:
            return ""

        result = self.model.transcribe(audio_path)
        return result["text"]


stt_pipeline = STTPipeline()
