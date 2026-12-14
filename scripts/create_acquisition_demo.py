"""
Creator Engine — Standalone Reproducible Acquisition Demo Generator (`scripts/create_acquisition_demo.py`)

Creates an isolated SQLite database (migrated via Alembic `0001..0003` to head) + realistic
synthetic brand, campaign, 7-step production workflow DAG, 3-item CSV batch run, rendered
SVG/PNG/PDF/ZIP deliverables, WAV audio waveform/fades, and composed WebM video assets inside
a caller-specified output folder. Never touches protected repository databases. Zero paid APIs.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict

import cv2
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
API_ROOT = REPO_ROOT / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine  # noqa: E402

from engines.campaign.batch_engine import execute_batch_generation, parse_batch_csv  # noqa: E402
from engines.campaign.workflow_engine import execute_production_workflow  # noqa: E402
from engines.quality.quality_gate import apply_quality_auto_fixes  # noqa: E402
from engines.reflow.reflow_solver import get_scene_templates  # noqa: E402
from engines.rendering.audio.audio_processor import extract_wav_waveform_peaks, process_audio_wav  # noqa: E402
from engines.rendering.creative_renderer import render_scene_raster, render_scene_to_pdf, render_scene_to_svg  # noqa: E402
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary  # noqa: E402
from engines.rendering.video_composer import compose_video_timeline  # noqa: E402


def _demo_brand_dna() -> Dict[str, Any]:
    return {
        "schemaVersion": "1.0.0",
        "brandVersionId": "bv_acq_demo_v1",
        "brandName": "Aurora Cloud Labs",
        "deterministicRules": {
            "enforcementMode": "deterministic",
            "palette": {
                "primary": "#7650D7",
                "secondary": "#20232E",
                "accent": "#49D5DF",
                "background": "#101116",
                "surface": "#191B24",
                "text_primary": "#F0F0F6",
                "text_inverse": "#101116",
            },
            "typography": {
                "heading": {"family": "system-ui", "weights": [600, 700], "minSizePx": 24, "tracking": -0.01},
                "body": {"family": "system-ui", "weights": [400, 500], "minSizePx": 14, "tracking": 0.0},
                "caption": {"family": "monospace", "weights": [500], "minSizePx": 12, "tracking": 0.02},
            },
            "logoGovernance": {
                "logoAssetId": "asset://aurora_logo",
                "minWidthPx": 96,
                "clearSpaceRatio": 0.25,
                "allowedCorners": ["top-left", "top-right"],
            },
            "lexicalRules": {
                "maxHeadlineWords": 12,
                "restrictedWords": ["guarantee", "miracle", "magic"],
                "requiredDisclaimers": [],
            },
            "minContrastBody": 4.5,
            "minContrastLarge": 3.0,
            "enforcedSafeZones": ["square_clean", "ig_story", "tiktok_reels", "landscape_web"],
        },
        "advisoryGuidance": {
            "enforcementMode": "advisory_non_deterministic",
            "voiceTone": "authoritative",
            "ctaStyle": "direct_action",
            "creativeDirectionNotes": ["Keep CTA anchored bottom-left with clean safe-zone buffer"],
            "allowOptionalAiCopyRewrite": False,
        },
    }


async def build_demo_package(out_dir: str) -> Dict[str, Any]:
    root = Path(out_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)

    # 1. Isolated SQLite DB migrated cleanly via Alembic 0001..0003
    db_file = root / "creator_engine_demo.db"
    if db_file.exists():
        db_file.unlink()
    cfg = Config(str(REPO_ROOT / "database" / "alembic" / "alembic.ini"))
    cfg.set_main_option("script_location", str(REPO_ROOT / "database" / "alembic"))
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_file.as_posix()}")
    command.upgrade(cfg, "head")

    from app.core.auth import hash_password  # noqa: E402
    from app.models.business import BrandKit  # noqa: E402
    from app.models.creative import BrandDNAVersion, SceneDocument  # noqa: E402
    from app.models.identity import Profile, Workspace, WorkspaceMember  # noqa: E402

    eng = create_async_engine(f"sqlite+aiosqlite:///{db_file.as_posix()}", future=True)
    sess_maker = async_sessionmaker(bind=eng, class_=AsyncSession, expire_on_commit=False)

    brand_dna = _demo_brand_dna()
    tpl = get_scene_templates()[0]["scene"]
    fixed = apply_quality_auto_fixes(tpl, brand_dna_input=brand_dna)

    async with sess_maker() as db:
        u = Profile(
            id="demo-user-01",
            email="demo-buyer@example.com",
            password_hash=hash_password("DemoBuyer!2026"),
            full_name="Acquisition Evaluator",
            onboarding_completed=True,
        )
        ws = Workspace(id="demo-ws-01", name="Acquisition Demo Workspace", slug="acq-demo-ws", owner_id="demo-user-01")
        mem = WorkspaceMember(id="demo-mem-01", workspace_id="demo-ws-01", user_id="demo-user-01", role="owner")
        bk = BrandKit(id="demo-bk-01", workspace_id="demo-ws-01", name="Aurora Cloud Labs")
        bv = BrandDNAVersion(
            id="bv_acq_demo_v1",
            brand_kit_id="demo-bk-01",
            workspace_id="demo-ws-01",
            version_no=1,
            brand_name="Aurora Cloud Labs",
            dna_json=json.dumps(brand_dna),
        )
        scn = SceneDocument(
            id="demo-scn-01",
            workspace_id="demo-ws-01",
            brand_version_id="bv_acq_demo_v1",
            title="Aurora Hero Campaign",
            kind="graphic",
            current_version_no=1,
            scene_json=json.dumps(fixed["scene"]),
            quality_score=fixed["after"]["score"],
            created_by_id="demo-user-01",
        )
        db.add_all([u, ws, mem, bk, bv, scn])
        await db.commit()
    await eng.dispose()

    # 2. Render SVG, PNG, PDF artifacts
    renders_dir = root / "renders"
    svg_info = render_scene_to_svg(fixed["scene"], str(renders_dir / "hero.svg"), brand_dna_input=brand_dna)
    png_info = render_scene_raster(fixed["scene"], str(renders_dir / "hero.png"), image_format="png", brand_dna_input=brand_dna)
    pdf_info = render_scene_to_pdf(fixed["scene"], str(renders_dir / "hero.pdf"), brand_dna_input=brand_dna)

    # 3. Execute 7-Step Production Workflow DAG
    wf_res = await execute_production_workflow(
        brief={
            "campaign_name": "Q1 Acquisition Showcase",
            "offer": "Brand-Governed Creative Infrastructure",
            "objective": "Prove deterministic SceneGraph + QualityGate export",
            "audience": "Product Buyers",
            "cta": "Inspect SDK",
            "aspect_ratio": "9:16",
        },
        output_dir=str(root / "workflow"),
        brand_dna_input=brand_dna,
    )

    # 4. Execute 3-item CSV Batch Production
    csv_sample = (
        "slug,headline,subtext,cta,aspect_ratio\n"
        "sq-launch,Ship On-Brand Visuals,Zero off-palette colors or collisions,Explore,1:1\n"
        "reel-launch,9:16 Safe Zone Aware,Automated TikTok & Reels framing,Start Free,9:16\n"
        "web-banner,Headless SDK Integration,Embed creative automation via REST,Read Docs,16:9\n"
    )
    batch_res = execute_batch_generation(
        batch_name="acquisition-sample-pack",
        rows=parse_batch_csv(csv_sample),
        output_dir=str(root / "batch"),
        brand_dna_input=brand_dna,
    )

    # 5. Synthetic Audio Fade + Waveform & Video 9:16 Overlay Export
    ffmpeg = get_ffmpeg_binary()
    raw_wav = root / "media" / "demo_tone.wav"
    raw_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [ffmpeg, "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1.5", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", str(raw_wav)],
        check=True,
        capture_output=True,
    )
    proc_wav = root / "media" / "demo_mastered.wav"
    wav_meta = await process_audio_wav(str(raw_wav), str(proc_wav), fade_in_sec=0.25, fade_out_sec=0.25, normalize=True)
    peaks = extract_wav_waveform_peaks(str(proc_wav), bins=64)

    raw_webm = root / "media" / "demo_clip.webm"
    subprocess.run(
        [ffmpeg, "-y", "-f", "lavfi", "-i", "testsrc=duration=1.2:size=640x360:rate=15", "-c:v", "libvpx-vp9", "-b:v", "400k", str(raw_webm)],
        check=True,
        capture_output=True,
    )
    video_info = await compose_video_timeline(
        clips=[{"path": str(raw_webm), "start_sec": 0.0, "end_sec": 1.0}],
        output_path=str(root / "media" / "demo_vertical_9x16.webm"),
        aspect_ratio="9:16",
        overlay_text="Aurora Cloud Labs",
    )

    summary = {
        "database_path": str(db_file),
        "renders": {"svg_bytes": svg_info["file_size_bytes"], "png_bytes": png_info["file_size_bytes"], "pdf_bytes": pdf_info["file_size_bytes"]},
        "workflow_status": wf_res["status"],
        "batch_succeeded": f"{batch_res['succeeded_items']}/{batch_res['total_items']}",
        "audio_duration_s": wav_meta["duration_seconds"],
        "audio_waveform_bins": peaks["bins"],
        "video_export_bytes": video_info["file_size_bytes"],
    }
    (root / "demo_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create isolated Creator Engine acquisition demo package")
    parser.add_argument("--out-dir", required=True, help="Isolated output directory path")
    args = parser.parse_args()
    print(json.dumps(asyncio.run(build_demo_package(args.out_dir)), indent=2))
