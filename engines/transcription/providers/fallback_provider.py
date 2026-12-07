import os
from typing import Dict, Any, List, Optional
from engines.transcription.validation.validator import validate_transcript_segments

class DeterministicFallbackProvider:
    """
    Explicit synthetic demonstration transcript generator for isolated unit tests ONLY.
    Refuses to run unless explicit_demo=True is passed by test harness.
    """
    def __init__(self, model_size: str = "synthetic-demo-only"):
        self.model_size = model_size

    async def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = "en",
        max_duration: float = 30.0,
        word_timestamps: bool = True,
        explicit_demo: bool = False,
    ) -> Dict[str, Any]:
        if not explicit_demo:
            raise RuntimeError(
                "AI transcription unavailable: synthetic fallback provider cannot be used for real transcription requests."
            )
        if not os.path.isfile(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        # Deterministic sample segments scaled to duration
        dur = min(max_duration, 45.0)
        chunk_dur = max(3.0, dur / 3)

        raw_segments = [
            {
                "start": 0.5,
                "end": min(dur, 0.5 + chunk_dur),
                "text": "Welcome to UniEraX Creator Engine, the all-in-one AI operating system for modern creators.",
                "confidence": 0.98,
                "words": [
                    {"word": "Welcome", "start": 0.5, "end": 1.0, "probability": 0.99},
                    {"word": "to", "start": 1.0, "end": 1.2, "probability": 0.99},
                    {"word": "UniEraX", "start": 1.2, "end": 1.8, "probability": 0.98},
                    {"word": "Creator", "start": 1.8, "end": 2.3, "probability": 0.98},
                    {"word": "Engine.", "start": 2.3, "end": 2.8, "probability": 0.97}
                ]
            },
            {
                "start": min(dur, 0.5 + chunk_dur + 0.5),
                "end": min(dur, 0.5 + chunk_dur * 2),
                "text": "Transforming one long video into viral multi-platform clips with accurate boundary alignment.",
                "confidence": 0.96,
                "words": [
                    {"word": "Transforming", "start": 5.0, "end": 5.6, "probability": 0.97},
                    {"word": "one", "start": 5.6, "end": 5.9, "probability": 0.98},
                    {"word": "long", "start": 5.9, "end": 6.3, "probability": 0.98},
                    {"word": "video", "start": 6.3, "end": 6.8, "probability": 0.99}
                ]
            }
        ]

        validated = validate_transcript_segments(raw_segments, max_duration=max_duration)
        full_text = " ".join([s["text"] for s in validated])

        return {
            "provider": "synthetic-demo-only",
            "is_synthetic_demo": True,
            "ai_available": False,
            "warning": "SYNTHETIC_DEMO_TRANSCRIPT_NOT_GENERATED_FROM_AUDIO",
            "model_size": self.model_size,
            "language": language or "en",
            "language_confidence": 0.0,
            "full_text": full_text,
            "word_count": len(full_text.split()),
            "segments": validated
        }
