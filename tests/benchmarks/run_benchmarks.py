"""
Creator Engine — Reproducible Performance Benchmark Suite.

Measures real startup, database, SceneGraph reflow, BrandDNA QualityGate,
creative rendering (SVG/PNG/JPEG/PDF/ZIP), audio processing, and frontend bundle metrics
on an isolated temporary directory without modifying any protected database.
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import tempfile
import time
import tracemalloc
import wave
from pathlib import Path
from typing import Any, Dict

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
API_ROOT = REPO_ROOT / "apps" / "api"
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

from engines.quality.quality_gate import evaluate_scene_quality  # noqa: E402
from engines.reflow.reflow_solver import get_scene_templates, reflow_scene_graph  # noqa: E402
from engines.reflow.scene_graph import validate_scene_graph  # noqa: E402
from engines.rendering.audio.audio_processor import process_audio_wav  # noqa: E402
from engines.rendering.creative_renderer import (  # noqa: E402
    build_creative_zip_package,
    render_scene_raster,
    render_scene_to_pdf,
    render_scene_to_svg,
)


def _sample_brand_dna() -> Dict[str, Any]:
    return {
        "schemaVersion": "1.0.0",
        "brandVersionId": "bv_bench_01",
        "brandName": "Acme Meridian",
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
                "logoAssetId": "asset://logo_acme_01",
                "minWidthPx": 96,
                "clearSpaceRatio": 0.25,
                "allowedCorners": ["top-left", "top-right"],
            },
            "lexicalRules": {
                "maxHeadlineWords": 12,
                "restrictedWords": ["guarantee", "miracle"],
                "requiredDisclaimers": [],
            },
            "minContrastBody": 4.5,
            "minContrastLarge": 3.0,
            "enforcedSafeZones": ["tiktok_reels", "ig_story", "square_clean"],
        },
        "advisoryGuidance": {
            "enforcementMode": "advisory_non_deterministic",
            "voiceTone": "authoritative",
            "ctaStyle": "direct_action",
            "creativeDirectionNotes": ["Keep headline high contrast"],
            "allowOptionalAiCopyRewrite": False,
        },
    }


def _sample_scene() -> Dict[str, Any]:
    return get_scene_templates()[0]["scene"]


def measure_cold_api_import() -> Dict[str, Any]:
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{REPO_ROOT}{os.pathsep}{API_ROOT}"
    env["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
    env["JWT_SECRET"] = "benchmark-only-non-prod-secret-key-at-least-32-chars"
    start = time.perf_counter()
    res = subprocess.run(
        [sys.executable, "-c", "from app.main import app; print(len(app.routes))"],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return {
        "cold_import_ms": round(elapsed_ms, 2),
        "returncode": res.returncode,
        "route_count": int(res.stdout.strip().splitlines()[-1]) if res.returncode == 0 and res.stdout.strip() else 0,
    }


async def measure_db_queries(tmp_dir: str) -> Dict[str, Any]:
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
    from sqlalchemy.orm import sessionmaker
    from app.core.database import Base
    import app.models  # noqa: F401
    from app.models.business import BrandKit
    from app.models.creative import BrandDNAVersion, SceneDocument
    from app.models.identity import Profile, Workspace, WorkspaceMember

    db_file = Path(tmp_dir) / "bench.db"
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_file.as_posix()}", echo=False)
    async_sess = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    t0 = time.perf_counter()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    ddl_ms = (time.perf_counter() - t0) * 1000.0

    dna = json.dumps(_sample_brand_dna())
    raw_scene = json.dumps(_sample_scene())
    async with async_sess() as db:
        u = Profile(id="u_bench", email="bench@example.com", full_name="Bench User", password_hash="h")
        w = Workspace(id="w_bench", name="Bench WS", slug="bench-ws", owner_id="u_bench")
        m = WorkspaceMember(id="m_bench", workspace_id="w_bench", user_id="u_bench", role="owner")
        bk = BrandKit(id="bk_bench", workspace_id="w_bench", name="Bench Brand")
        db.add_all([u, w, m, bk])
        for i in range(100):
            db.add(
                BrandDNAVersion(
                    id=f"brand_{i:03d}",
                    brand_kit_id="bk_bench",
                    workspace_id="w_bench",
                    version_no=i + 1,
                    brand_name=f"Brand {i}",
                    dna_json=dna,
                )
            )
            db.add(
                SceneDocument(
                    id=f"scene_{i:03d}",
                    workspace_id="w_bench",
                    title=f"Scene {i}",
                    scene_json=raw_scene,
                )
            )
        t_insert = time.perf_counter()
        await db.commit()
        insert_200_rows_ms = (time.perf_counter() - t_insert) * 1000.0

        t_q = time.perf_counter()
        rows = (
            await db.execute(select(SceneDocument).where(SceneDocument.workspace_id == "w_bench"))
        ).scalars().all()
        select_100_scenes_ms = (time.perf_counter() - t_q) * 1000.0

    await engine.dispose()
    return {
        "schema_ddl_ms": round(ddl_ms, 2),
        "insert_200_rows_ms": round(insert_200_rows_ms, 2),
        "select_100_scenes_ms": round(select_100_scenes_ms, 2),
        "rows_returned": len(rows),
    }


def measure_engines(tmp_dir: str) -> Dict[str, Any]:
    raw_scene = _sample_scene()
    brand_dna = _sample_brand_dna()

    t0 = time.perf_counter()
    for _ in range(100):
        sg = validate_scene_graph(raw_scene)
        for ratio in ("1:1", "4:5", "9:16", "16:9"):
            reflow_scene_graph(sg, ratio, brand_dna_input=brand_dna)
    reflow_400_ops_ms = (time.perf_counter() - t0) * 1000.0

    t1 = time.perf_counter()
    for _ in range(100):
        evaluate_scene_quality(raw_scene, brand_dna)
    qg_100_ops_ms = (time.perf_counter() - t1) * 1000.0

    tracemalloc.start()
    svg_path = Path(tmp_dir) / "bench.svg"
    t_svg = time.perf_counter()
    svg_res = render_scene_to_svg(raw_scene, str(svg_path), brand_dna_input=brand_dna)
    svg_ms = (time.perf_counter() - t_svg) * 1000.0

    png_path = Path(tmp_dir) / "bench.png"
    t_png = time.perf_counter()
    render_scene_raster(raw_scene, str(png_path), image_format="png", brand_dna_input=brand_dna)
    png_ms = (time.perf_counter() - t_png) * 1000.0

    pdf_path = Path(tmp_dir) / "bench.pdf"
    t_pdf = time.perf_counter()
    render_scene_to_pdf(raw_scene, str(pdf_path), brand_dna_input=brand_dna)
    pdf_ms = (time.perf_counter() - t_pdf) * 1000.0

    zip_path = Path(tmp_dir) / "bench_pack.zip"
    t_zip = time.perf_counter()
    build_creative_zip_package(
        output_path=str(zip_path),
        files={"square.svg": str(svg_path), "square.png": str(png_path), "square.pdf": str(pdf_path)},
        manifest={"benchmark": True},
    )
    zip_ms = (time.perf_counter() - t_zip) * 1000.0
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "reflow_400_ops_ms": round(reflow_400_ops_ms, 2),
        "reflow_per_op_ms": round(reflow_400_ops_ms / 400.0, 3),
        "quality_gate_100_ops_ms": round(qg_100_ops_ms, 2),
        "render_svg_ms": round(svg_ms, 2),
        "svg_bytes": svg_res["file_size_bytes"],
        "render_png_ms": round(png_ms, 2),
        "png_bytes": png_path.stat().st_size,
        "render_pdf_ms": round(pdf_ms, 2),
        "pdf_bytes": pdf_path.stat().st_size,
        "export_zip_ms": round(zip_ms, 2),
        "zip_bytes": zip_path.stat().st_size,
        "render_peak_traced_mem_mb": round(peak_bytes / (1024 * 1024), 2),
    }


async def measure_audio(tmp_dir: str) -> Dict[str, Any]:
    wav_in = Path(tmp_dir) / "tone_in.wav"
    wav_out = Path(tmp_dir) / "tone_out.wav"
    sr = 44100
    t = np.linspace(0, 2.0, int(sr * 2.0), endpoint=False)
    samples = (np.sin(2 * np.pi * 440.0 * t) * 16000).astype(np.int16)
    with wave.open(str(wav_in), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(samples.tobytes())

    t0 = time.perf_counter()
    res = await process_audio_wav(
        str(wav_in),
        str(wav_out),
        trim_start=0.2,
        trim_end=1.8,
        gain_db=-3.0,
        highpass_hz=80,
        normalize=True,
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "process_audio_wav_ms": round(elapsed_ms, 2),
        "out_bytes": wav_out.stat().st_size if wav_out.exists() else 0,
        "duration_sec": res.get("duration_sec", 0.0),
    }


def measure_frontend_bundles() -> Dict[str, Any]:
    report: Dict[str, Any] = {}
    for app_name in ("studio", "website", "dashboard"):
        dist_dir = REPO_ROOT / "apps" / app_name / "dist"
        if not dist_dir.exists():
            report[app_name] = {"exists": False}
            continue
        js_files = sorted(dist_dir.rglob("*.js"), key=lambda p: p.stat().st_size, reverse=True)
        css_files = sorted(dist_dir.rglob("*.css"), key=lambda p: p.stat().st_size, reverse=True)
        report[app_name] = {
            "exists": True,
            "js_chunk_count": len(js_files),
            "largest_js_kb": round(js_files[0].stat().st_size / 1024, 2) if js_files else 0.0,
            "total_js_kb": round(sum(p.stat().st_size for p in js_files) / 1024, 2),
            "total_css_kb": round(sum(p.stat().st_size for p in css_files) / 1024, 2),
        }
    return report


def run_all() -> Dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="ce_bench_") as tmp_dir:
        cold = measure_cold_api_import()
        db = asyncio.run(measure_db_queries(tmp_dir))
        eng = measure_engines(tmp_dir)
        aud = asyncio.run(measure_audio(tmp_dir))
        fe = measure_frontend_bundles()
    return {
        "cold_api_import": cold,
        "database_sqlite": db,
        "creative_engines": eng,
        "audio_processing": aud,
        "frontend_bundles": fe,
    }


if __name__ == "__main__":
    print(json.dumps(run_all(), indent=2))
