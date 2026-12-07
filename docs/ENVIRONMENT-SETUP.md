# UniEraX Creator Engine — Environment Setup Guide
**Phase 02 Developer & Operations Manual**

## 1. System Requirements & Hardware Baseline

UniEraX is built to run smoothly on standard laptops as well as dedicated GPU workstations:

| Component | Minimum Specification | Recommended Specification |
| :--- | :--- | :--- |
| **Operating System** | Windows 10/11 64-bit, macOS 12+, Ubuntu 22.04+ | Windows 11 Pro / Ubuntu 24.04 LTS |
| **Processor** | 4-Core Intel Core i5 / AMD Ryzen 5 | 8-Core Intel Core i7/i9 or Apple Silicon M2/M3 |
| **Memory (RAM)** | 8 GB RAM | 16 GB - 32 GB RAM |
| **Graphics (GPU)** | Integrated Graphics (Intel UHD 620 / Iris Xe) | NVIDIA RTX 3060+ (CUDA 12.x) |
| **Storage** | 20 GB free SSD storage | 100 GB+ NVMe SSD |
| **Runtimes** | Node.js v20+ & Python 3.10 - 3.14 | Node.js v22.x LTS & Python 3.12/3.14 |

---

## 2. Environment Variables Configuration

Copy `.env.example` to `.env` in the root and in `apps/api/.env`:

```bash
cp .env.example .env
cp apps/api/.env.example apps/api/.env
```

### Key Parameters:
```env
# Application Environment
APP_ENV=development
PORT=8000
HOST=0.0.0.0
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001

# Database Configuration (Defaults to Sovereign Local SQLite)
DATABASE_URL=sqlite+aiosqlite:///./storage/unierax.db
# For Supabase PostgreSQL, uncomment:
# DATABASE_URL=postgresql+asyncpg://postgres:[YOUR-PASSWORD]@db.[YOUR-PROJECT-REF].supabase.co:5432/postgres

# Supabase Auth & JWT Configuration
SUPABASE_URL=https://[YOUR-PROJECT-REF].supabase.co
SUPABASE_PUBLISHABLE_KEY=eyJhbGci...
SUPABASE_SERVICE_ROLE_KEY=eyJhbGci...
JWT_SECRET=unierax-creator-sovereign-development-secret-key-2026-min-32-chars
JWT_ALGORITHM=HS256

# Media Storage
MEDIA_STORAGE_ROOT=storage/uploads
```

---

## 3. Environment Validation Script

Before starting the servers, run the automated environment validator:

```bash
python scripts/validate-env.py
```

This script verifies:
1. Python version and required runtime libraries (`sqlalchemy`, `pydantic`, `pyjwt`, `fastapi`).
2. Database accessibility (creates SQLite engine and tables if not present).
3. JWT secret configuration.
4. Storage directory structure (`storage/uploads`, `previews`, `exports`, `temporary`).

---

## 4. Starting the Application Services

### Terminal 1: Modular FastAPI Backend
```bash
# Starts API server on port 8000
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --app-dir apps/api
```
- API Base URL: `http://localhost:8000/api/v1`
- Interactive OpenAPI Docs: `http://localhost:8000/docs`
- Health Probe: `http://localhost:8000/api/v1/health`

### Terminal 2: Creator Studio Dashboard
```bash
npm run dev:dashboard
```
- Local Studio: `http://localhost:3001`
- Includes live project synchronization, workspace switching, and onboarding wizard.

### Terminal 3: Marketing Website
```bash
npm run dev:website
# or preview:
npm run preview --workspace=apps/website
```
- Marketing Site: `http://localhost:3000`

---

## 5. Running the Automated Verification Suite

Run the full end-to-end verification suite:
```bash
# Frontend & Backend sanity tests (63 tests)
node scripts/test-runner.js

# Backend API integration tests (14 tests)
python apps/api/tests/test_api_v1.py
```
Both test suites should report **100% PASS** with zero failures.
