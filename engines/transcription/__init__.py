import os
import logging
from typing import Dict, Any, Optional
from engines.transcription.preprocessing.audio_extractor import extract_audio_for_transcription
from engines.transcription.providers.faster_whisper_provider import FasterWhisperProvider
from engines.transcription.providers.fallback_provider import DeterministicFallbackProvider

logger = logging.getLogger("unierax.transcription")


class TranscriptionUnavailableError(RuntimeError):
    """Raised when no real speech-to-text model is available."""


class TranscriptionEngine:
    """
    Unified speech-to-text facade for Creator Engine.
    Runs Faster-Whisper local model inference and fails explicitly when unavailable
    rather than fabricating fake promotional transcripts.
    """
    def __init__(self, model_size: str = "base", allow_synthetic_demo: bool = False):
        self.model_size = model_size
        self.allow_synthetic_demo = allow_synthetic_demo
        self.faster_provider = FasterWhisperProvider(model_size=model_size)
        self.fallback_provider = DeterministicFallbackProvider(model_size="fallback")

    def diagnostics(self) -> Dict[str, Any]:
        """Report local Faster-Whisper availability and cached offline model weights honestly."""
        import importlib.util
        cached_models = self.faster_provider.discover_cached_models()
        installed = importlib.util.find_spec("faster_whisper") is not None
        return {
            "faster_whisper_installed": installed,
            "requested_model": self.model_size,
            "cached_models": cached_models,
            "model_cached": len(cached_models) > 0,
            "offline_ready": bool(installed and len(cached_models) > 0),
            "allow_synthetic_demo": self.allow_synthetic_demo,
        }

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
            result.setdefault("is_synthetic_demo", False)
            return result
        except Exception as e:
            if self.allow_synthetic_demo:
                logger.warning("Explicit synthetic demo mode enabled; generating labeled demo transcript.")
                return await self.fallback_provider.transcribe(
                    wav_path,
                    language=language,
                    max_duration=max_duration,
                    word_timestamps=word_timestamps,
                    explicit_demo=True,
                )
            logger.error("Faster-Whisper transcription unavailable (%s); failing explicitly without synthetic fallback.", type(e).__name__)
            raise TranscriptionUnavailableError(
                "AI transcription unavailable: faster-whisper model weights or runtime dependency not configured."
            ) from e
        finally:
            # Cleanup intermediate WAV
            try:
                if os.path.isfile(wav_path):
                    os.remove(wav_path)
            except Exception:
                pass
