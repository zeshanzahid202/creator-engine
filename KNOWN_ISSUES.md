# UniEraX Creator Engine — Known Issues & Blockers

1. **External AI Providers (`Ollama` / Cloud LLMs):** `engines/intelligence/providers/ollama_provider.py` requires a local Ollama instance (`http://localhost:11434`); when unavailable, the engine falls back to heuristic NLP, and `apps/brand-studio` uses clearly labeled rule-based templates (`DATA-PLAN.md`).
2. **Social Platform Publishing APIs:** Direct OAuth publishing to YouTube/TikTok/Instagram (`MultiPublishing.jsx`) is a UI workflow without live third-party OAuth credentials in this workspace.
3. **MediaPipe / Real-ESRGAN Optional Dependencies:** `requirements.txt` covers core FastAPI/SQLAlchemy/PyJWT/cryptography; optional heavy ML libraries (`mediapipe`, `realesrgan`) must be installed separately if enabling GPU/landmark tracking beyond `opencv-python` and `scenedetect`.
4. **SDK Replacement (`apps/brand-studio/`):** `@hatch/space-sdk` was replaced with a local Node.js v24 `node:sqlite` + `drizzle-orm/sqlite-proxy` + local disk blob store (`apps/brand-studio/sdk/`).
5. **Workspace Isolation:** `apps/brand-studio` uses React 19 + Tailwind v4 and is intentionally kept outside root npm `workspaces` (which use React 18 + Tailwind v3 for `apps/website` & `apps/dashboard`) to prevent dependency hoisting conflicts.
