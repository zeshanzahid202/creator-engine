# Creator Engine — Isolated Acquisition Demo Sandbox (`acquisition/25-demo-sandbox/`)

**Purpose:** Allow qualified buyers to explore verified Creator Engine functionality locally using synthetic sample data, without exposing private development databases, credentials, external AI keys, or unrestricted source distribution.

---

## 1. Security & Isolation Guarantees
1. **Zero Production DB Access:** Launches with a brand-new temporary SQLite database inside `%TEMP%\creator_engine_demo_sandbox\` migrated via Alembic `0001..0003`. Repository development databases remain completely untouched.
2. **Zero Personal AI Keys:** Runs purely on the built-in `deterministic` copy engine (`allow_deterministic_fallback=True` explicit in demo calls; zero `OPENAI_API_KEY` or `GEMINI_API_KEY` required).
3. **Localhost Binding Only:** API binds strictly to `127.0.0.1:8010` and Studio UI to `127.0.0.1:3015`. **Never expose publicly or bind `0.0.0.0` without production TLS & reverse proxy hardening.**
4. **Controlled Non-Admin Demo Account:** Seeds a standard workspace member (`demo-buyer@example.com` / `DemoBuyer!2026`, role `owner` inside isolated sandbox workspace `ws_acq_demo` only; no cross-tenant or global admin access).
5. **Resettable State:** Pass `-Reset` to `run-sandbox-demo.ps1` (or rerun `scripts/create_acquisition_demo.py`) to wipe `%TEMP%\creator_engine_demo_sandbox\` and regenerate fresh demo projects, brands, campaigns, WAV/WebM outputs, and SHA-256 ZIP exports.

---

## 2. Included Synthetic Seed Package (`scripts/create_acquisition_demo.py`)
- **Sample Brand (`BrandDNA v1.0`):** `Aurora Cloud Labs` (`#7650D7` primary, `#49D5DF` accent, restricted lexical list `["guarantee", "miracle", "magic"]`, safe zones `square_clean`, `ig_story`, `tiktok_reels`, `landscape_web`).
- **Sample Brief & CSV Catalog:** [`sample_brand_brief.json`](sample_brand_brief.json) & [`sample_batch.csv`](sample_batch.csv) (3 product variants for `{{headline}}` / `{{cta}}` substitution).
- **Pre-Rendered Outputs Generated on Startup:** Verified `SVG 1.1`, `PNG`, `PDF 1.4`, `WAV` audio fade/waveform, `WebM` multi-track timeline export, `WorkflowDAG` 7-step execution log, and SHA-256 campaign `ZIP`.

---

## 3. Quick Local Startup Commands
### Generate Offline Demo Export Package Only (No Server Needed)
```powershell
python scripts/create_acquisition_demo.py --out-dir "$env:TEMP\creator_engine_demo_sandbox"
```
### Launch Interactive Sandbox (API + Studio on Localhost)
```powershell
powershell -ExecutionPolicy Bypass -File acquisition/25-demo-sandbox/run-sandbox-demo.ps1
```
Then open `http://127.0.0.1:3015`, sign in with `demo-buyer@example.com` / `DemoBuyer!2026`, and inspect `Overview`, `BrandDNA Studio`, `Writing Studio`, `Design Canvas`, `Campaign Factory`, `Workflows & Batch`, and `Assets, Audio & Video`.
