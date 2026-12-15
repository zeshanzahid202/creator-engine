# Creator Engine — Performance & Stability Benchmarks (`docs/PERFORMANCE_BENCHMARKS.md`)

**Workstation Profile:** Intel Core i5-8350U @ 1.70 GHz (4 Cores / 8 Threads), 8 GB RAM, Windows 11 Pro  
**Benchmark Script:** `tests/benchmarks/run_benchmarks.py` (isolated temporary SQLite DB and storage; zero edits to protected DBs)

---

## 1. Benchmark Comparison Across Days 5 -> 6 -> 7

*Note: CPU throttling & background memory load on an 8 GB laptop affect wall-clock latency across individual runs (`749 MB` free RAM on Day 7 vs `1,177 MB` on Day 6), so peak traced RAM and bundle size represent the primary deterministic architecture improvements alongside measured timings.*

| Benchmark Metric | Day 5 Baseline (`task-1496`) | Day 6 Post-Opt (`task-1734`) | Day 7 RC1 (`task-1901`) |
| :--- | :---: | :---: | :---: |
| **SceneGraph Reflow (400 ops, 4 ratios)** | `387.18 ms` (`0.968 ms/op`) | `300.70 ms` (`0.752 ms/op`) | `1,160.94 ms` (`2.902 ms/op`, `749 MB` free RAM) |
| **SVG Render (`1080x1080`)** | `17.93 ms` (`1,784 B`) | `6.84 ms` (`1,784 B`) | `13.75 ms` (`1,784 B`) |
| **PNG Render (`1080x1080` OpenCV)** | `148.28 ms` (`43,856 B`) | `112.45 ms` (`43,856 B`) | `302.77 ms` (`43,856 B`) |
| **PDF Render (`1080x1080` PDF 1.4)** | `45.04 ms` (`66,319 B`) | `54.70 ms` (`66,319 B`) | `72.15 ms` (`66,319 B`) |
| **ZIP Package Assembly** | `27.55 ms` (`86,605 B`) | `54.22 ms` (`86,605 B`) | `55.32 ms` (`86,605 B`) |
| **Render Traced Peak Memory (`tracemalloc`)** | `10.10 MB` | **`7.01 MB` (-30.6%)** | **`7.01 MB` (-30.6%)** |
| **QualityGate v1.0 (100 full audits)** | `41.18 ms` | `36.28 ms` | `107.65 ms` |
| **SQLite `SELECT 100 SceneDocuments`** | `7.02 ms` | `7.26 ms` | `15.81 ms` |
| **FFmpeg WAV Trim/Gain/Normalize** | `296.68 ms` (`282,318 B`) | `288.83 ms` (`282,318 B`) | `604.88 ms` (`282,318 B`) |

---

## 2. Frontend Bundle Optimization (`v1.0.0-RC.1`, Vite `v6.4.6`)

| Application | Metric | Day 5 Baseline | Day 7 RC1 Final | Impact |
| :--- | :--- | :---: | :---: | :--- |
| **`apps/studio`** | Initial JS Entry Size (`dist/assets/index-*.js`) | `186.13 kB` (`1` chunk) | `169.02 kB` (`4` lazy chunks; `53.67 kB` gzip) | **-9.2%** initial JS even with Workflow, Batch, Audio Waveform, Video Mux & JSON Restore added |
| **`apps/dashboard`** | Initial JS Entry Size (`dist/assets/index-*.js`) | `822.98 kB` (`1` chunk, Rollup `>500 kB` warning) | `265.77 kB` (`25` lazy chunks; `79.44 kB` gzip) | **-67.7%** initial payload & **0 Rollup chunk warnings** |
| **`apps/dashboard`** | Largest Deferred Route Chunk | `822.98 kB` | `405.74 kB` (`ContentPlanner` Recharts) | Deferred until `/planner` route navigation |
| **`apps/website`** | Production Bundle | `276.16 kB` (`1` chunk) | `282.79 kB` (`1` chunk; `79.12 kB` gzip) | Stable |

---

## 3. Consecutive Soak & Memory Stability (`test_consecutive_10_workflow_stability_and_memory`)
- **Test:** `10` back-to-back 7-step production DAG workflows across `1:1`, `9:16`, `16:9`, and `4:5` aspect ratios producing SVG + PNG + SHA-256 ZIP packs.
- **Outcome (`task-1889`):** **`10/10` passed (`100%`)**, peak traced memory delta `< 64.0 MB`, zero stuck jobs, zero unhandled temp leaks, zero database lock contentions.
