import os
import asyncio
from typing import Dict, Any, List, Optional
from engines.transcription.validation.validator import validate_transcript_segments

class FasterWhisperProvider:
    """
    Local speech transcription provider using faster-whisper (CTranslate2).
    Optimized for CPU inference on Windows with int8 quantization.
    Supports English, Urdu, Hindi, Spanish, French, and all Whisper languages.
    """
    def __init__(self, model_size: str = "base", device: str = "cpu", compute_type: str = "int8"):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self._model = None

    def _load_model(self):
        if self._model is None:
            # Python 3.14 compatibility wrapper for tokenizers/huggingface_hub open()
            import builtins
            orig_open = builtins.open
            builtins.open = lambda *a, **k: orig_open(*a, **{k_: v_ for k_, v_ in k.items() if k_ != "metadata_errors"})

            from faster_whisper import WhisperModel
            # Download or load cached model weights locally in user cache
            self._model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type,
                cpu_threads=4,
                num_workers=1
            )
        return self._model

    async def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        max_duration: float = 86400.0,
        word_timestamps: bool = True
    ) -> Dict[str, Any]:
        """
        Transcribes the provided audio file asynchronously via a threadpool.
        """
        if not os.path.isfile(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        loop = asyncio.get_running_loop()

        def _sync_transcribe():
            model = self._load_model()
            # If language is None or 'auto', Whisper auto-detects
            lang_param = language if (language and language.lower() not in ["auto", ""]) else None
            segments_gen, info = model.transcribe(
                audio_path,
                language=lang_param,
                word_timestamps=word_timestamps,
                vad_filter=True, # Built-in Silero VAD to prune non-speech silence
                beam_size=5
            )

            raw_segments = []
            for seg in segments_gen:
                words_list = []
                if word_timestamps and hasattr(seg, "words") and seg.words:
                    for w in seg.words:
                        words_list.append({
                            "word": w.word.strip(),
                            "start": w.start,
                            "end": w.end,
                            "probability": getattr(w, "probability", 0.95)
                        })

                raw_segments.append({
                    "start": seg.start,
                    "end": seg.end,
                    "text": seg.text.strip(),
                    "confidence": getattr(seg, "avg_logprob", 0.95),
                    "words": words_list
                })

            return {
                "detected_language": info.language,
                "language_probability": getattr(info, "language_probability", 1.0),
                "duration": info.duration,
                "raw_segments": raw_segments
            }

        result = await loop.run_in_executor(None, _sync_transcribe)
        validated = validate_transcript_segments(result["raw_segments"], max_duration=max_duration)

        full_text = " ".join([s["text"] for s in validated if s["text"]])

        return {
            "provider": "faster-whisper",
            "model_size": self.model_size,
            "language": result["detected_language"],
            "language_confidence": round(result["language_probability"], 3),
            "full_text": full_text,
            "word_count": len(full_text.split()),
            "segments": validated
        }
