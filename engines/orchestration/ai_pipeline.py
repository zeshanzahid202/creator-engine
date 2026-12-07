import os
import logging
from typing import Dict, Any, List, Optional, Callable
from engines.transcription import TranscriptionEngine
from engines.audio_analysis import detect_silence_intervals, calculate_speech_density
from engines.scene_analysis import detect_scenes
from engines.intelligence.providers.ollama_provider import OllamaProvider
from engines.clipping.candidates.generator import generate_clip_candidates
from engines.rendering.trimming.trimmer import trim_video

logger = logging.getLogger("unierax.ai_pipeline")

class AIPipelineOrchestrator:
    """
    Coordinates the multi-stage local AI Clipping & Highlight Intelligence Engine:
    1. Audio Extraction & Transcription (Faster-Whisper)
    2. Scene Cut Detection (PySceneDetect / FFmpeg)
    3. Audio Speech & Silence Detection (FFmpeg silencedetect)
    4. Semantic Window Analysis & Highlight Scoring (Ollama / Deterministic Ranker)
    5. Boundary Refinement & Deduplication
    6. Candidate Preview Generation (Phase 03 FFmpeg Trimmer)
    """
    def __init__(self, whisper_model: str = "base", ollama_url: str = "http://127.0.0.1:11434"):
        self.transcription_engine = TranscriptionEngine(model_size=whisper_model)
        self.ollama_provider = OllamaProvider(base_url=ollama_url)

    async def run(
        self,
        video_path: str,
        media_duration: float,
        workspace_id: str,
        media_asset_id: str,
        project_id: Optional[str] = None,
        language: Optional[str] = None,
        max_clips: int = 5,
        min_clip_duration: float = 15.0,
        max_clip_duration: float = 60.0,
        target_platform: str = "tiktok",
        render_previews: bool = True,
        on_progress: Optional[Callable[[str, int, str], Any]] = None
    ) -> Dict[str, Any]:
        async def report(stage: str, pct: int, msg: str):
            logger.info(f"[{stage}] {pct}% - {msg}")
            if on_progress:
                try:
                    await on_progress(stage, pct, msg)
                except Exception as e:
                    logger.debug(f"Progress callback error: {e}")

        # Stage 1: Audio Extraction & Transcription
        await report("TRANSCRIBING", 15, "Transcribing speech audio with local AI engine...")
        transcript_data = await self.transcription_engine.transcribe_video(
            video_path=video_path,
            language=language,
            max_duration=media_duration,
            word_timestamps=True
        )

        # Stage 2: Scene Detection
        await report("ANALYZING_SCENES", 45, "Detecting visual scene boundaries and transitions...")
        scenes = await detect_scenes(video_path, max_duration=media_duration)

        # Stage 3: Silence & Audio Activity
        await report("DETECTING_SILENCE", 60, "Analyzing speech pauses and silence intervals...")
        silences = await detect_silence_intervals(video_path, noise_db=-30.0, min_silence_duration=0.35)
        speech_metrics = calculate_speech_density(transcript_data.get("segments", []), total_duration=media_duration)

        # Stage 4: Semantic Highlighting & Candidate Ranking
        await report("DETECTING_HIGHLIGHTS", 75, "Analyzing hooks, key concepts and ranking clip candidates...")
        candidates = await generate_clip_candidates(
            transcript_segments=transcript_data.get("segments", []),
            silences=silences,
            scenes=scenes,
            media_duration=media_duration,
            max_clips=max_clips,
            min_clip_duration=min_clip_duration,
            max_clip_duration=max_clip_duration,
            target_platform=target_platform,
            ollama_provider=self.ollama_provider
        )

        # Stage 5: Candidate Previews Generation via Phase 03 Trimmer
        if render_previews and candidates:
            await report("RENDERING_PREVIEWS", 85, f"Rendering {len(candidates)} highlight clip previews...")
            previews_root = os.getenv("STORAGE_PREVIEWS", "./storage/previews")
            previews_dir = os.path.join(previews_root, workspace_id, "clips")
            os.makedirs(previews_dir, exist_ok=True)

            for idx, cand in enumerate(candidates):
                clip_out_name = f"{media_asset_id}_clip_{idx + 1}_{int(cand['start_time'])}_{int(cand['end_time'])}.mp4"
                clip_out_path = os.path.join(previews_dir, clip_out_name)

                try:
                    # Lossless cut for rapid preview rendering
                    await trim_video(
                        input_path=video_path,
                        output_path=clip_out_path,
                        start_seconds=cand["start_time"],
                        end_seconds=cand["end_time"],
                        accurate=False
                    )
                    cand["preview_path"] = clip_out_path
                except Exception as err:
                    logger.warning(f"Preview trim failed for candidate {idx + 1}: {err}")
                    cand["preview_path"] = None

        await report("READY_FOR_REVIEW", 100, f"Analysis complete! {len(candidates)} high-retention highlights ready.")

        return {
            "transcript": transcript_data,
            "scenes": scenes,
            "silences": silences,
            "speech_metrics": speech_metrics,
            "candidates": candidates
        }
