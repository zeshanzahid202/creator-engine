# UniEraX Creator Engine

> **Tagline:** One Video. Endless Possibilities.

Consolidated **UniEraX Creator Engine** monorepo combining the Local-First Video/AI Studio OS and the Brand/Campaign Design & Writing Studio:

## Applications

1. **`apps/website/`** — Public Creator Engine Marketing Website (Vite + React 18, Port `3000`)
2. **`apps/dashboard/`** — Creator Studio OS with 15 Studio Views (Video Editor, AI Clipping, Captions, Smart Reframe, Color Grading, Enhancement Lab, AI Writing, Thumbnail Studio, Content Planner, Multi-Publishing, Media Library, Agency Suite, Port `3001`)
3. **`apps/api/`** — Python FastAPI Backend (`unierax.db` SQLite + SQLAlchemy + Alembic migrations, Port `8000`)
4. **`apps/worker/` & `engines/`** — FFmpeg, Faster-Whisper INT8, PySceneDetect, MediaPipe/OpenCV, and optional Ollama local AI pipelines
5. **`apps/brand-studio/`** — Recovered TypeScript + Drizzle + SQLite (`app.db`) Brand Kit, Campaign Brief/Plan Generator, 2D Canvas Design Studio, Writing Studio, Immutable Review Links, PNG Render Verification, and Campaign ZIP Exporter (Server Port `4003`, Client Port `5173`)

## Installation

```bash
npm run install:all
pip install -r apps/api/requirements.txt
```

## Development

```bash
# Website + Dashboard
npm run dev

# Brand Studio (TS + Drizzle + SQLite)
npm run dev:brand-studio

# Python FastAPI Backend (:8000)
npm run dev:api
```

## Build, Typecheck & Testing

```bash
npm run typecheck
npm run build
npm test
python -m pytest apps/api/tests tests
```
