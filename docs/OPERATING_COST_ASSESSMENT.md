# Creator Engine — Infrastructure & Operating Cost Assessment (`docs/OPERATING_COST_ASSESSMENT.md`)

**Prepared For:** Acquirer Infrastructure & Finance Diligence (`2026-12-16`)  
**Principle:** Strictly separates **mandatory base runtime costs** from **optional cloud/AI add-ons**; cites current official provider baseline tiers verified `2026-12-16`. No external paid infrastructure was purchased by UniEraX (`PKR 0` additional dev cash expenditure).

---

## 1. Deployment Tiers & Hardware Requirements

### 1.1 Local Workstation / Single-Tenant Evaluation (Verified Active)
- **Hardware Verified:** Intel i5-8350U (4C/8T @ 1.70 GHz), `8 GB` RAM, `~2 GB` code + deps (`7.02 MB` compressed clean-room zip), zero GPU required.
- **Database & Media:** Embedded SQLite WAL (`0` external DB server cost) + local filesystem storage + system FFmpeg/LGPL binary.
- **Software / API Cost:** **$0 / month** when running deterministic rules engine + SVG/PNG/PDF/WAV/WebM exports.

### 1.2 Self-Hosted Single-Node Cloud Production (Illustrative Baseline — Official DigitalOcean Tiers `2026`)
| Layer | Recommended Baseline Spec | Official Reference Pricing (`2026-12-16`) | Mandatory vs Optional |
| :--- | :--- | :---: | :---: |
| **App + Worker VPS (`4 GB` Pilot)** | `2 vCPU`, `4 GB` RAM, `80 GiB` SSD, `4 TB` egress | **`$24 / month`** (DigitalOcean Basic Regular SSD) | Mandatory (Pilot) |
| **App + Worker VPS (`8 GB` Team)** | `4 vCPU`, `8 GB` RAM, `160 GiB` SSD, `5 TB` egress | **`$48 / month`** (DigitalOcean Basic Regular SSD) | Mandatory (Scale) |
| **Managed Backups / Extra Block Storage** | Automated VM snapshots (`~20%–30%` VM cost) + media volume | `~$4.80–$14.40/mo` backups + `$0.05 / GiB-month` storage | Recommended |
| **Postgres & Redis (Optional Multi-Node Split)** | Managed PostgreSQL + Celery/Redis broker | `$15 – $60+ / mo` depending on vendor tier | Required ONLY for HA / >5 concurrent teams |

### 1.3 AI-Enabled Deployment Costs (100% Optional)
Creator Engine operates fully without paid LLM subscriptions (`deterministic_rule_engine` or local **Ollama** inside Docker/host RAM — though 7B–8B quantized Ollama models practically require `16 GB` RAM / GPU VPS if enabled in cloud). If buyer enables BYOK Cloud AI:
- **OpenAI `gpt-4o-mini` *(Verified `2026-12-16`)*:** `$0.15 / 1M` input tokens · `$0.60 / 1M` output tokens (`$0.075` cached input). At ~`1,000` tokens/campaign copy call, `10,000` copy generations cost roughly **`~$4–$6/month`** in API usage.
- **Google `gemini-2.5-flash` *(Verified `2026-12-16`)*:** `$0.30 / 1M` input tokens · `$2.50 / 1M` output tokens (`$0.03` cached read, 50% Batch API discount). `10,000` generations average **`~$10–$18/month`**.

### 1.4 Commercial SaaS Production Engineering & Maintenance Overhead (Non-Infra)
For a strategic buyer already operating SaaS products, marginal ongoing duties are **dependency patching** (FastAPI/React npm updates), **S3/CDN egress** for rendered MP4/WebM downloads, **Redis/Celery worker scaling** for parallel rendering, and **optional H.264/AAC codec patent review** if enabling MP4 exports rather than WebM VP9 defaults.
