# Creator Engine — Performance & Scalability Benchmarks (`docs/PERFORMANCE_BENCHMARKS.md`)

**Workstation Profile:** Intel Core i5-8350U @ 1.70 GHz (4 Cores / 8 Threads), `8 GB` RAM, Windows 11 Pro  
**Verification Date (Latest Run):** **2026-12-16 (Day 12 Independent Due Diligence)**  
**Benchmark Tools:** `tests/benchmarks/run_benchmarks.py` + `verify_indep_install.py` (isolated clean checkout HTTP measurements) + `scripts/create_acquisition_demo.py` (zero modifications to protected DBs).

---

## 1. Benchmark Comparison Across Days 5 -> 6 -> 7 -> 12

*Hardware Note: Wall-clock CPU timings vary noticeably on a thermally/memory-constrained 8 GB i5-8350U laptop (`749 MB` free RAM on Day 7 vs cooler run on Day 12). Peak traced RAM and byte outputs confirm deterministic scaling behavior.*

| Benchmark Metric | Day 5 Baseline | Day 6 Post-Opt | Day 7 RC1 | Day 12 Independent (`2026-12-16`) |
| :--- | :---: | :---: | :---: | :---: |
| **Cold API Import (`app.main`)** | — | — | — | **`5,093.2 ms`** |
| **Full Uvicorn Lifespan Boot (Clean Checkout)** | — | — | — | **`8,570.1 ms`** *(Warm restart: `5,838.7 ms`)* |
| **SQLite Schema DDL (`benchmarks`) / Alembic `0001..0003`** | — | — | — | `1,744.95 ms` DDL / **`5,492.6 ms`** full Alembic (`39` tables) |
| **SQLite `INSERT` 200 rows / `SELECT` 100 scenes** | `— / 7.02 ms` | `— / 7.26 ms` | `— / 15.81 ms` | **`66.32 ms`** `200` inserts / **`13.97 ms`** `100` selects |
| **SceneGraph Reflow (`400` ops, 4 ratios)** | `387.18 ms` (`0.968 ms/op`) | `300.70 ms` (`0.752 ms/op`) | `1,160.94 ms` (`2.902 ms/op`) | **`630.55 ms`** (`1.576 ms/op`) |
| **SVG Render (`1080x1080`)** | `17.93 ms` (`1,784 B`) | `6.84 ms` (`1,784 B`) | `13.75 ms` (`1,784 B`) | **`31.86 ms`** (`1,784 B`) |
| **PNG Render (`1080x1080` OpenCV)** | `148.28 ms` (`43,856 B`) | `112.45 ms` (`43,856 B`) | `302.77 ms` (`43,856 B`) | **`263.71 ms`** (`43,856 B`) |
| **PDF Render (`1080x1080` PDF 1.4)** | `45.04 ms` (`66,319 B`) | `54.70 ms` (`66,319 B`) | `72.15 ms` (`66,319 B`) | **`68.93 ms`** (`66,319 B`) |
| **ZIP Package Assembly** | `27.55 ms` (`86,605 B`) | `54.22 ms` (`86,605 B`) | `55.32 ms` (`86,605 B`) | **`55.74 ms`** (`86,605 B`) |
| **Render Traced Peak Memory (`tracemalloc`)** | `10.10 MB` | **`7.01 MB`** | **`7.01 MB`** | **`7.01 MB`** *(identical flat ceiling)* |
| **QualityGate v1.0 (`100` full audits)** | `41.18 ms` | `36.28 ms` | `107.65 ms` | **`90.75 ms`** |
| **FFmpeg WAV Trim/Gain/Normalize** | `296.68 ms` (`282,318 B`) | `288.83 ms` (`282,318 B`) | `604.88 ms` (`282,318 B`) | **`426.53 ms`** (`282,318 B`) |

---

## 2. Live End-to-End HTTP Latency (Clean Checkout on `127.0.0.1:8112`, `2026-12-16`)

| Live HTTP Operation | Status Code | Measured Round-Trip Latency | Payload / Output |
| :--- | :---: | :---: | :--- |
| `POST /api/v1/auth/register` (Argon2id) | `200` | **`311.8 ms`** | User + default workspace |
| `POST /api/v1/auth/login` (Argon2id + JWT) | `200` | **`254.0 ms`** | Bearer JWT issued |
| `POST /api/v1/writing/generate` (`deterministic`) | `201` | **`58.9 ms`** | Compliant `CopyDocument` + BrandDNA audit |
| `POST /api/v1/campaigns/` (3 channels + reflow) | `201` | **`115.5 ms`** | 3 linked `SceneDocument` + `CopyDocument` deliverables |
| `POST /api/v1/campaigns/{id}/export-zip` | `200` | **`852.9 ms`** | Complete campaign ZIP export (`PNG+SVG+PDF+manifest`) |
| `POST /api/v1/batch/execute` (3 CSV rows `1:1/9:16/16:9`) | `201` | **`620.0 ms`** | `3/3` batch renders + bundle ZIP |
| `GET /api/v1/projects/{id}` (post-restart recovery) | `200` | **`63.1 ms`** | Full SQLite persistence verified |

---

## 3. Production Bundle Sizes (`dist/`, Verified `2026-12-16`)
- **`apps/studio`:** `4` JS chunks (`165.06 kB` largest / `212.92 kB` total JS, `3.44 kB` CSS) — zero chunk-size warnings.
- **`apps/dashboard`:** `25` JS chunks (`396.23 kB` largest / `830.06 kB` total JS, `49.36 kB` CSS).
- **`apps/website`:** `1` JS chunk (`276.16 kB`, `37.57 kB` CSS).

---

## 4. Consecutive Soak & Scalability Limits (Honest Bottlenecks)
1. **Verified Soak:** `test_consecutive_10_workflow_stability_and_memory` passes inside pytest (`10/10` consecutive 7-step DAG workflows, `< 64.0 MB` peak memory growth).
2. **Known Enterprise Scaling Bottlenecks (Unverified at Multi-Tenant Scale):**
   - **SQLite Write Concurrency:** Local single-file SQLite enforces write serialization (`WAL`/single writer); production multi-tenant deployment must use PostgreSQL (`DATABASE_URL=postgresql+asyncpg://...`).
   - **Synchronous Batch/ZIP Endpoint Latency:** Rendering 100+ high-res CSV batch items or multiple parallel WebM transcodes inside request threads will saturate CPU/memory on an 8 GB node (~`200–300 ms/PNG`, seconds per video encode) until offloaded to distributed **Celery/Redis** workers.
   - **No Load-Tested Concurrent Multi-Node Benchmark:** `2026-12-16` tests verify **single-node / 8 GB workstation** latency and stability; horizontal Kubernetes load testing (`100+` req/s) has not been executed (`PKR 0` constraint).
