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

    @classmethod
    def discover_cached_models(cls) -> List[str]:
        """Inspect local HuggingFace hub cache for pre-downloaded Systran/faster-whisper models."""
        cache_roots = [
            os.environ.get("HF_HUB_CACHE", "").strip(),
            os.path.join(os.path.expanduser("~"), ".cache", "huggingface", "hub"),
        ]
        found: List[str] = []
        for root in cache_roots:
            if not root or not os.path.isdir(root):
                continue
            for entry in os.listdir(root):
                if entry.startswith("models--Systran--faster-whisper-"):
                    size_name = entry.split("models--Systran--faster-whisper-", 1)[1]
                    snaps = os.path.join(root, entry, "snapshots")
                    if os.path.isdir(snaps) and os.listdir(snaps):
                        if size_name not in found:
                            found.append(size_name)
        return sorted(found)

    def _load_model(self):
        if self._model is None:
            cached = self.discover_cached_models()
            effective_size = self.model_size
            local_only = effective_size in cached
            if not local_only and cached:
                # Prefer an existing cached local weight snapshot (e.g., base/tiny) offline at zero network cost
                effective_size = "base" if "base" in cached else cached[0]
                local_only = True

            # Temporary Python 3.14 compatibility wrapper for tokenizers/huggingface_hub open(), restored in finally
            import builtins
            orig_open = builtins.open
            builtins.open = lambda *a, **k: orig_open(
                *a, **{k_: v_ for k_, v_ in k.items() if k_ != "metadata_errors"}
            )
            try:
                from faster_whisper import WhisperModel
                self._model = WhisperModel(
                    effective_size,
                    device=self.device,
                    compute_type=self.compute_type,
                    cpu_threads=4,
                    num_workers=1,
                    local_files_only=local_only,
                )
            finally:
                builtins.open = orig_open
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
            audio_input: Any = audio_path
            if audio_path.lower().endswith(".wav"):
                try:
                    import wave
                    import numpy as np
                    with wave.open(audio_path, "rb") as wf:
                        rate = wf.getframerate()
                        width = wf.getsampwidth()
                        nch = wf.getnchannels()
                        if width == 2 and wf.getnframes() > 0:
                            frames = wf.readframes(wf.getnframes())
                            pcm = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
                            if nch > 1:
                                pcm = pcm.reshape(-1, nch).mean(axis=1)
                            if rate != 16000 and len(pcm) > 1:
                                target_len = max(1, int(round(len(pcm) * 16000.0 / float(rate))))
                                pcm = np.interp(
                                    np.linspace(0.0, float(len(pcm) - 1), target_len),
                                    np.arange(len(pcm), dtype=np.float32),
                                    pcm,
                                ).astype(np.float32)
                            audio_input = pcm
                except Exception:
                    audio_input = audio_path

            segments_gen, info = model.transcribe(
                audio_input,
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
