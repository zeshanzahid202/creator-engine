import os
import logging
from typing import Dict, Any, Optional
from engines.transcription.preprocessing.audio_extractor import extract_audio_for_transcription
from engines.transcription.providers.faster_whisper_provider import FasterWhisperProvider
from engines.transcription.providers.fallback_provider import DeterministicFallbackProvider

logger = logging.getLogger("unierax.transcription")

class TranscriptionEngine:
    """
    Unified speech-to-text facade for UniEraX Creator Engine.
    Attempts Faster-Whisper local model inference first; gracefully falls back
    to deterministic extraction if offline or uninitialized.
    """
    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self.faster_provider = FasterWhisperProvider(model_size=model_size)
        self.fallback_provider = DeterministicFallbackProvider(model_size="fallback")

    async def transcribe_video(
        self,
        video_path: str,
        language: Optional[str] = None,
        max_duration: float = 86400.0,
        word_timestamps: bool = True
    ) -> Dict[str, Any]:
        # 1. Extract clean 16kHz mono audio
        wav_path = await extract_audio_for_transcription(video_path)

        try:
            # 2. Attempt real Faster-Whisper inference
            logger.info(f"Starting Faster-Whisper transcription on {wav_path} (model: {self.model_size})...")
            result = await self.faster_provider.transcribe(
                wav_path,
                language=language,
                max_duration=max_duration,
                word_timestamps=word_timestamps
            )
            return result
        except Exception as e:
            logger.warning(f"Faster-Whisper inference unavailable or failed ({e}). Falling back to deterministic provider.")
            return await self.fallback_provider.transcribe(
                wav_path,
                language=language,
                max_duration=max_duration,
                word_timestamps=word_timestamps
            )
        finally:
            # Cleanup intermediate WAV
            try:
                if os.path.isfile(wav_path):
                    os.remove(wav_path)
            except Exception:
                pass
