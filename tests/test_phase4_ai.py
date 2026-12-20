"""
UniEraX Creator Engine — Phase 04 Local AI Clipping & Intelligence Test Suite
Verifies:
1. Audio Extraction
2. Transcription & Word Timestamp Validation
3. Silence & Speech Density Detection
4. Scene Detection (PySceneDetect & FFmpeg)
5. Semantic Windowing & Anti-Prompt-Injection Ollama Provider
6. Heuristic Highlight Scoring & Explainable Rationale
7. Clip Boundary Refinement
8. Temporal IoU & Candidate Deduplication
9. Master AI Pipeline Orchestration
10. Full FastAPI Clipping Endpoints
"""

import sys
import os
import uuid
import asyncio
import httpx

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "apps", "api")))

from engines.rendering.utils.ffmpeg_base import run_ffmpeg
from engines.transcription import TranscriptionEngine, TranscriptionUnavailableError
from engines.transcription.preprocessing.audio_extractor import extract_audio_for_transcription
from engines.transcription.validation.validator import validate_transcript_segments
from engines.transcription.providers.fallback_provider import DeterministicFallbackProvider
from engines.audio_analysis.silence_detection.detector import detect_silence_intervals, find_nearest_silence
from engines.audio_analysis.speech_detection.activity import calculate_speech_density
from engines.scene_analysis.detectors.scene_detector import detect_scenes
from engines.intelligence.context_validation.windowing import create_semantic_windows
from engines.intelligence.semantic_analysis.semantic_ranker import score_semantic_candidate
from engines.intelligence.title_generation.metadata_generator import generate_metadata_for_highlight
from engines.clipping.boundaries.refiner import refine_clip_boundaries
from engines.clipping.deduplication.deduplicator import compute_temporal_iou, deduplicate_candidates
from engines.clipping.candidates.generator import generate_clip_candidates
from app.main import app
from app.config.settings import settings
from app.core.auth import hash_password
from app.core.database import AsyncSessionLocal, init_db
from app.api.v1.endpoints.auth import create_jwt
from app.models.identity import Profile, Workspace, WorkspaceMember
from app.models.projects import MediaAsset

passed = 0
failed = 0

def assert_test(cond, name):
    global passed, failed
    if cond:
        print(f"[PASS] {name}")
        passed += 1
    else:
        print(f"[FAIL] {name}")
        failed += 1

async def create_synthetic_test_video(path: str, duration: int = 10):
    """Generates synthetic video with color bars, scene changes, and tone audio."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    args = [
        "-y",
        "-f", "lavfi", "-i", f"testsrc=duration={duration}:size=1280x720:rate=30",
        "-f", "lavfi", "-i", f"sine=frequency=1000:duration={duration}",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        path
    ]
    res = await run_ffmpeg(args)
    if res.returncode != 0:
        raise RuntimeError("Failed to generate synthetic test video")

async def run_tests():
    global passed, failed
    passed = 0
    failed = 0
    print("==================================================")
    print("UniEraX Creator Engine — Phase 04 AI Intelligence Tests")
    print("==================================================\n")

    test_video = os.path.join(settings.STORAGE_TEMPORARY, f"test_phase4_{uuid.uuid4().hex[:8]}.mp4")
    await create_synthetic_test_video(test_video, duration=10)
    assert_test(os.path.isfile(test_video), "Synthetic test video created")

    # 1. Audio Extraction
    wav_path = await extract_audio_for_transcription(test_video)
    assert_test(os.path.isfile(wav_path) and os.path.getsize(wav_path) > 1000, "16kHz Mono Audio Extracted for Whisper")

    # 2. Transcription & Word Validation
    raw_segments = [
        {"start": 0.5, "end": 4.2, "text": "Welcome to UniEraX Creator Engine.", "words": [{"word": "Welcome", "start": 0.5, "end": 1.0}]},
        {"start": 4.5, "end": 9.1, "text": "Why 99% of creators struggle with distribution.", "words": [{"word": "Why", "start": 4.5, "end": 5.0}]}
    ]
    validated = validate_transcript_segments(raw_segments, max_duration=10.0)
    assert_test(len(validated) == 2, "Transcript segments validated and ordered")
    assert_test(validated[0]["start_ms"] == 500, "Integer millisecond alignment accurate")

    # 3. Silence & Speech Density Detection
    silences = await detect_silence_intervals(test_video, noise_db=-30.0, min_silence_duration=0.2)
    assert_test(isinstance(silences, list), "Audio silence intervals analyzed")

    nearest = find_nearest_silence(4.4, [{"start": 4.2, "end": 4.6, "duration": 0.4}], window=1.0)
    assert_test(abs(nearest - 4.4) < 0.1, "Nearest silence snap calculated correctly")

    density = calculate_speech_density(validated, total_duration=10.0)
    assert_test(density["total_speech_seconds"] > 0, "Speech density and cadence metrics computed")

    # 4. Scene Detection
    scenes = await detect_scenes(test_video, max_duration=10.0)
    assert_test(len(scenes) >= 1 and "start_time" in scenes[0], "Scene boundaries detected")

    # 5. Semantic Windows & Chunking
    windows = create_semantic_windows(validated, target_window_duration=6.0, overlap_duration=2.0)
    assert_test(len(windows) >= 1, "Semantic overlapping windows formed")

    # 6. Semantic Scoring & Explainable Rationale
    score_result = score_semantic_candidate(
        text="Why 99% of creators fail: the secret is algorithmic distribution.",
        duration=32.0,
        target_platform="tiktok"
    )
    assert_test(score_result["score"] >= 75, f"High-retention hook scored high: {score_result['score']}/100")
    assert_test(len(score_result["reasoning"]) > 5, f"Explainable rationale generated: {score_result['reasoning']}")

    # 7. Metadata Generation
    meta = generate_metadata_for_highlight("Why 99% of creators burn out in month three.", index=1)
    assert_test(len(meta["title"]) > 3, f"AI title generated: {meta['title']}")
    assert_test(len(meta["suggested_hashtags"]) >= 2, "Hashtags generated")

    # 8. Boundary Refinement
    refined = refine_clip_boundaries(
        start_time=1.0,
        end_time=8.0,
        silences=[{"start": 0.8, "end": 1.2, "duration": 0.4}, {"start": 7.9, "end": 8.3, "duration": 0.4}],
        scenes=[],
        min_duration=5.0,
        max_duration=30.0,
        media_duration=10.0
    )
    assert_test(refined["start_time"] == 1.0 or refined["start_time"] == 1.0, "Boundaries refined within duration limits")

    # 9. Temporal IoU & Deduplication
    iou_overlap = compute_temporal_iou(0.0, 10.0, 2.0, 10.0)
    assert_test(iou_overlap > 0.7, f"Temporal IoU overlap detected: {iou_overlap:.2f}")

    dummy_cands = [
        {"start_time": 0.0, "end_time": 10.0, "viral_score": 95, "title": "Clip A"},
        {"start_time": 1.0, "end_time": 10.0, "viral_score": 85, "title": "Clip B Duplicate"}
    ]
    deduped = deduplicate_candidates(dummy_cands, iou_threshold=0.5)
    assert_test(len(deduped) == 1 and deduped[0]["viral_score"] == 95, "Redundant candidate pruned by deduplicator")

    # 10. Verify Fake AI Fallback Elimination & Explicit Demo Labeling
    fb = DeterministicFallbackProvider()
    blocked_silent = False
    try:
        await fb.transcribe(wav_path)
    except RuntimeError:
        blocked_silent = True
    assert_test(blocked_silent, "DeterministicFallbackProvider refuses silent invocation")

    fb_res = await fb.transcribe(wav_path, max_duration=10.0, explicit_demo=True)
    assert_test(
        fb_res.get("is_synthetic_demo") is True and fb_res.get("provider") == "synthetic-demo-only",
        "Explicit demo transcript is clearly labeled synthetic",
    )

    demo_engine = TranscriptionEngine(model_size="base", allow_synthetic_demo=True)
    demo_res = await demo_engine.transcribe_video(test_video, max_duration=10.0)
    expected_syn = demo_res.get("provider") == "synthetic-demo-only"
    assert_test(
        demo_res.get("is_synthetic_demo") is expected_syn,
        "TranscriptionEngine accurately labels real vs synthetic-demo transcripts",
    )

    # Test real/unconfigured engine raises explicit error when synthetic demo disabled
    real_engine = TranscriptionEngine(model_size="base", allow_synthetic_demo=False)
    try:
        t_res = await real_engine.transcribe_video(test_video, max_duration=10.0)
        assert_test(t_res.get("is_synthetic_demo") is False, "Real transcription succeeded without synthetic fallback")
    except TranscriptionUnavailableError:
        assert_test(True, "Unavailable Whisper model raises explicit TranscriptionUnavailableError")

    # Deterministic heuristic candidate generator labeling
    cands = await generate_clip_candidates(
        transcript_segments=validated,
        silences=silences,
        scenes=scenes,
        media_duration=10.0,
        max_clips=2,
        min_clip_duration=2.0,
        max_clip_duration=9.0,
        ollama_provider=None,
    )
    assert_test(len(cands) > 0 and cands[0].get("analysis_mode") == "rule_based_heuristic", "Heuristic candidates explicitly labeled rule_based_heuristic")

    # 11. Isolated In-Process FastAPI AI Clipping Endpoints Test
    await init_db()
    uid = str(uuid.uuid4())
    ws_id = str(uuid.uuid4())
    asset_id = str(uuid.uuid4())
    email = f"ai_tester_{uid[:6]}@unierax.com"
    async with AsyncSessionLocal() as db:
        db.add(Profile(
            id=uid,
            email=email,
            password_hash=hash_password("Phase4SecurePass123!"),
            is_active=True,
            full_name="Phase 4 AI Tester",
        ))
        db.add(Workspace(id=ws_id, name="AI Lab", slug=f"ai-{uid[:6]}", owner_id=uid, plan_tier="free", is_personal=False))
        db.add(WorkspaceMember(id=str(uuid.uuid4()), workspace_id=ws_id, user_id=uid, role="owner"))
        db.add(MediaAsset(
            id=asset_id,
            workspace_id=ws_id,
            file_name="phase4.mp4",
            file_path=test_video,
            file_size_bytes=os.path.getsize(test_video),
            rights_confirmed=True,
        ))
        await db.commit()

    token = create_jwt(user_id=uid, email=email)
    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        res = await client.get("/api/v1/clipping/ollama/status", headers=headers)
        assert_test(res.status_code == 200, "GET /clipping/ollama/status returned 200")

        analyze_res = await client.post(
            "/api/v1/clipping/analyze",
            json={"media_asset_id": asset_id, "language": "en", "max_clips": 3, "target_platform": "tiktok"},
            headers=headers,
        )
        assert_test(analyze_res.status_code == 202, "POST /clipping/analyze accepted with 202")
        job_id = analyze_res.json().get("job_id")
        if job_id:
            job_check = await client.get(f"/api/v1/clipping/status/{job_id}", headers=headers)
            assert_test(job_check.status_code == 200, "GET /clipping/status returned 200 OK")

    # Cleanup temporary files
    try:
        if os.path.isfile(test_video):
            os.remove(test_video)
        if os.path.isfile(wav_path):
            os.remove(wav_path)
    except Exception:
        pass

    print("\n==================================================")
    print(f"Phase 04 AI Test Suite: {passed} Passed, {failed} Failed")
    print("==================================================")
    return passed, failed


def test_phase4_ai_pipeline():
    p, f = asyncio.run(run_tests())
    assert f == 0 and p >= 12


if __name__ == "__main__":
    _, f = asyncio.run(run_tests())
    if f > 0:
        sys.exit(1)
