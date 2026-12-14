# Creator Engine — Performance Benchmarks (`docs/PERFORMANCE_BENCHMARKS.md`)

**Date:** 2026-12-14  
**Workstation Hardware:** Intel Core i5-8350U @ 1.70 GHz (4 Cores / 8 Threads), 8 GB RAM (`1,177.4 MB` free prior to Day 6 run, `57.00 GB` free disk), Windows 11  
**Benchmark Script:** `tests/benchmarks/run_benchmarks.py` (100% isolated temporary SQLite DB and storage; protected repository databases untouched; PKR 0)

---

## 1. Before vs After Day 6 Measured Results

All measurements below were captured with `python tests/benchmarks/run_benchmarks.py` at Day 5 HEAD (`5c1eae9`) vs Post-Day 6 optimization.

| Benchmark Metric | Day 5 Baseline | Day 6 Post-Optimization | Delta | Optimization Mechanism |
| :--- | :---: | :---: | :---: | :--- |
| **SceneGraph Reflow (400 ops, 4 ratios)** | `387.18 ms` (`0.968 ms/op`) | `300.70 ms` (`0.752 ms/op`) | **-22.3%** | Streamlined validation & hash recomputation |
| **SVG Render (`1080x1080`)** | `17.93 ms` | `6.84 ms` | **-61.9%** | Pre-built `<defs>` + single-pass string assembly |
| **PNG Render (`1080x1080` OpenCV)** | `148.28 ms` | `112.45 ms` | **-24.2%** | ROI-local pixel blending instead of full-frame `canvas.copy()` per layer |
| **Render Traced Peak Memory (`tracemalloc`)** | `10.10 MB` | `7.01 MB` | **-30.6%** | In-place opaque layer drawing + ROI-only alpha blend |
| **QualityGate v1.0 (100 full audits)** | `41.18 ms` | `36.28 ms` | **-11.9%** | Pre-resolved palette/font lookups despite adding font & corner rules |
| **FastAPI Cold App Import** | `3,844.38 ms` | `3,207.25 ms` | **-16.6%** | Cleaner startup module path & warm bytecode cache |
| **SQLite Schema DDL (`39` tables)** | `956.80 ms` | `990.16 ms` | `+3.5%` | Expected `+3` Day 6 tables (`workflow_runs`, `batch_jobs`, `batch_items`) |
| **SQLite `SELECT 100 SceneDocuments`** | `7.02 ms` | `7.26 ms` | `~flat` | Indexed workspace lookup (`idx_scene_workspace`) |
| **FFmpeg WAV Process (Trim/Gain/Normalize)** | `296.68 ms` | `288.83 ms` | **-2.6%** | Subprocess invocation + PCM 16-bit probe |

---

## 2. Frontend Bundle Optimization (Vite v6.4.6)

| Application | Metric | Day 5 Baseline | Day 6 Post-Splitting | Delta |
| :--- | :--- | :---: | :---: | :---: |
| **`apps/studio`** | Initial JS Entry Size (`dist/assets/index-*.js`) | `186.13 kB` (`1` chunk) | `164.20 kB` (`4` lazy chunks) | **-11.8%** initial JS (despite adding Workflow DAG + Batch UI) |
| **`apps/studio`** | Split Lazy Studio Chunks | `—` | `WorkflowAndBatchPanel` (`7.67 kB`), `DesignCanvasStudio` (`17.72 kB`), `ProductionPanels` (`22.10 kB`) | Loaded on demand via `React.lazy` |
| **`apps/dashboard`** | Initial JS Entry Size (`dist/assets/index-*.js`) | `822.98 kB` (`1` chunk, Rollup `>500 kB` warning) | `265.77 kB` (`25` chunks, `0` Rollup warnings) | **-67.7%** initial JS download (`79.44 kB` gzip) |
| **`apps/dashboard`** | Largest Deferred Route Chunk | `822.98 kB` | `405.74 kB` (`ContentPlanner` Recharts chunk) | Eliminated Rollup oversized-chunk warning |
| **`apps/website`** | Production Bundle | `276.16 kB` (`1` chunk) | `282.79 kB` (`1` chunk) | Stable |

---

## 3. Reproducibility Command

Run sequential verification anytime (safe, reads no protected databases):

```powershell
$env:PYTHONIOENCODING="utf-8"
python tests/benchmarks/run_benchmarks.py
```
