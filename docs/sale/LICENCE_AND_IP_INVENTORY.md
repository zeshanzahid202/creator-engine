# Creator Engine — Licence & IP Inventory (`LICENCE_AND_IP_INVENTORY.md`)

**Status:** Phase 6 — Engineering inventory only (**NOT legal advice / NOT formal licence clearance**)  
**Base Commit:** `1b640e33d52345288187ad455493ed8845543979` (`fix/phase5-security-hardening`)  
**Machine-Readable SBOM Companions:** `SBOM_PYTHON.cdx.json`, `SBOM_NODE.cdx.json`, `SBOM_MEDIA_RUNTIME.cdx.json`, `SBOM_RELEASE_RC3.cdx.json`, `docs/sbom/python_packages.json`  
**Notice File:** [`../../THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md)

---

## 1. Dependency Licence Summary (Verified from Repo SBOMs & Audits)

| Ecosystem | Count | Licence Posture | Audit Status | Risk Rating |
| :--- | :---: | :--- | :--- | :--- |
| **Root + Desktop npm** | `299` deps (root lockfile) + desktop wrapper | MIT / BSD-3-Clause / ISC (`react`, `konva`, `marked`, `cmdk`, `wavesurfer.js`, `lucide-react`, `electron`, `electron-builder`) | `npm audit --audit-level=high`: **0 vulnerabilities** (0 critical, 0 high, 0 moderate, 0 low) | LOW (notices preserved) |
| **Python runtime (`SBOM_PYTHON.cdx.json`)** | `81` dists | Primarily MIT / BSD-3-Clause / Apache-2.0 (`fastapi`, `pydantic`, `sqlalchemy`, `aiosqlite`, `alembic`, `pyjwt`, `uvicorn`, `starlette`, `httpx`, `cryptography`). **Exceptions:** `certifi` (`MPL-2.0`), `tqdm` (`MPL-2.0 AND MIT`), `ctranslate2` native DLLs (`cudnn64_9.dll`, `libiomp5md.dll` — vendor EULA review), `opencv-python` (`opencv_videoio_ffmpeg510_64.dll` — LGPLv2.1 notices), optional/unused `av` (`PyAV 19.0.2` wheel bundles GPL `libx264`/`libx265` — keep excluded). | `pip-audit`: **NOT RUN** (`No module named pip_audit` in local Python 3.14) | **MEDIUM–HIGH** (review `ctranslate2`, `opencv-python`, exclude `av`) |
| **External System Binary: FFmpeg** | `1` host binary | **Host binary is GPLv3** (`--enable-gpl --enable-version3 --enable-libx264 --enable-libx265 --enable-libxvid --enable-libvidstab`) | Not bundled in repo or desktop `resources/` | **HIGH (CLOSING BLOCKER if bundled)** |
| **Excluded `apps/brand-studio/`** | `346` npm entries | Express 5, Drizzle, React 19, JSZip (MIT elected), Lightning CSS (`MPL-2.0`), **`@hatch/space-sdk` (`NOASSERTION`)** | **EXCLUDED FROM DEAL** | **HIGH if ever included** |

---

## 2. FFmpeg Posture (Evidence-Based Conclusion)

- **Observed host binary (`ffmpeg -version`):** `ffmpeg version N-128227-g4811625b5f-20261031` configured with `--enable-gpl --enable-version3` plus GPL libraries (`libx264`, `libx265`, `libxvid`, `libvidstab`, `libaribcaption`, `libdvdread`, `libdvdnav`).
- **Bundled in git repo?** **NO** (zero `.exe`/`.dll`/`.so`/`.dylib`/`.wasm`/`.bin` files tracked in git).
- **Bundled in `dist_rc/desktop-win/win-unpacked/resources/`?** **NO** (only Electron's own Chromium `ffmpeg.dll` exists at app root; no standalone `ffmpeg.exe` is bundled in `resources/`).
- **Docker reference (`docker/Dockerfile.lgpl-ffmpeg`):** Configures FFmpeg `7.1.1` from source with `--disable-gpl --disable-nonfree --disable-static --enable-shared --enable-libvpx --enable-libopus --enable-libvorbis` (not executed/built in this Windows environment; requires Docker CI verification before claiming production LGPL clearance).
- **Conclusion:** Creator Engine source treats FFmpeg as a **buyer-supplied / host-installed binary** (`FFMPEG_PATH`/`FFPROBE_PATH`) gated by `MEDIA_REQUIRE_LGPL` and `MEDIA_ALLOW_GPL_CODECS`. Commercial redistribution of a **bundled** Windows installer with FFmpeg remains **BLOCKED** pending an audited LGPLv2.1+ FFmpeg binary and legal counsel sign-off.

---

## 3. Assets, Fonts, Stock, Templates & AI Providers

| Asset Class | Origin / Evidence in Repo | Bundled vs Catalog | Redistribution Posture |
| :--- | :--- | :--- | :--- |
| **Procedural SVG stock/previews** | Local clean-room procedural SVGs (`packages/shared/sampleMedia.js`, `engines/media/`) | Bundled | Proprietary / Creator Engine IP (confirm zero third-party source images) |
| **Fonts (`TypeVault`)** | Catalog metadata; Google Fonts CDN links removed from deliverable HTML (`THIRD_PARTY_NOTICES.md`) | Mostly catalog / optional runtime download | OFL-1.1 / Apache-2.0 for downloaded fonts — preserve upstream font licence files |
| **Icons (`lucide-react`, `@iconify-json/lucide`)** | npm dependencies | Bundled in JS chunks | ISC / MIT — preserve notices |
| **Templates / SceneGraph / Elements** | Clean-room JSON/TS definitions (`apps/studio`, `engines/`) | Bundled | Seller-asserted original work — confirm no third-party template cloning |
| **AI Providers (Gemini, Groq, OpenRouter, HF, Ollama, ComfyUI)** | **BYOK (Bring Your Own Key)** via Fernet-encrypted local vault | External / optional | Buyer supplies own API keys & accounts. **Zero seller keys ship.** |
| **Optional `yt-dlp`, `free_proxy` in host Python** | Local workstation Python packages | **NOT in requirements/deliverable** | Excluded from production manifests |

---

## 4. Buyer-Neutral Identity Inventory & Rename Map

**Phase 6 Decision:** Rather than performing a high-risk 40+-file mass rename of npm scopes and UI prose without a buyer-chosen brand name, this inventory documents **every remaining `UniEraX` / `@unierax/*` / `com.unierax.*` reference** in included paths so the buyer or Phase 6b can rename cleanly in one atomic pass once the final brand/domain is confirmed.

| Category | Exact Paths | Count | Safe Action at Transfer |
| :--- | :--- | :---: | :--- |
| **Desktop Packaging Metadata** | `apps/desktop/package.json:5,19,21` (`author`, `appId: com.unierax.creatorengine.desktop`, `copyright`) | `3` | Buyer provides final `appId` & copyright holder before signing installer |
| **npm Scope Names** | `package.json`, `apps/website/package.json`, `apps/website/vite.config.js`, `packages/ui/package.json`, `packages/shared/package.json`, `apps/website/src/components/Navbar.jsx` + 7 website pages importing `@unierax/ui` | `13` files | Atomic rename `@unierax/*` → `@creator-engine/*` (or buyer scope) after sale |
| **API / Worker / SDK Labels** | `apps/api/app/config/settings.py`, `apps/api/app/main.py`, `apps/api/app/core/logging.py`, `apps/api/.env.example`, `apps/worker/**`, `packages/python-sdk/**` | `~20` refs | Update `PROJECT_NAME`, `AUTH_ISSUER`, logger strings, CLI banner |
| **Historical Prose / UI Text** | `apps/website/src/pages/About.jsx`, `AgencySolutions.jsx`, `Clipping.jsx`, `Contact.jsx`, `CreatorSolutions.jsx`, `Editor.jsx`, `Pricing.jsx`, `Privacy.jsx`, `apps/studio/src/atelier2/*` | `~25` refs | Rebrand copy to buyer's chosen product name post-sale |
| **Legacy DB Filename Default** | `apps/api/app/config/settings.py:46` (`unierax.db`) | `1` | Keep backward-compat migration note if existing local DBs are renamed |
