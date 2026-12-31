# Creator Engine — Technical Demo Q&A (`DEMO_QA.md`)

Short, direct, honest answers for tough buyer diligence questions.

**1. Why is it being sold?**  
Creator Engine is a standalone local-first creative platform scoped for an exclusive one-buyer buyout so a focused owner can commercialize it separately from UniEraX.

**2. Which modules are partial?**  
Four of seventeen items (Launcher + 16 modules): **AI Video** (provider/ComfyUI gated), **Publishing** (offline `.ICS` only, live OAuth gated), **Analytics** (local SQLite counts only), and **Review & Collab** (HTTP polling, no WebSockets/CRDT).

**3. Is FFmpeg GPL?**  
The seller's local Windows dev binary is **GPLv3** (`--enable-gpl --enable-version3`), so it is **NOT bundled** in git or Electron `resources/`. Commercial redistribution must use either a buyer-supplied/host FFmpeg or an audited LGPLv2.1+ build (`docker/Dockerfile.lgpl-ffmpeg` draft).

**4. Is the Windows installer signed and standalone?**  
No. The existing `v1.1.0-RC.3` exe is **unsigned** (SmartScreen warning expected), predates Phases 3–6, and requires host Python 3.x + FFmpeg on `PATH`. We recommend the buyer rebuild from final SHA and sign post-transfer with their own certificate.

**5. Is PyAV (`av`) bundled?**  
No in clean installs — `# av>=14.0.0` is commented out in `apps/api/requirements.txt`. It exists only in the seller's dev Python environment and is not imported by Creator Engine core.

**6. What about security and `localStorage` tokens?**  
Phase 5 hardened auth: Argon2id passwords, strict HS256 JWT with `RevokedToken` logout, fail-closed `SECRET_KEY`, public registration disabled by default (`403`), explicit CORS (`:3000`, `:3002`), API CSP, and bounded rate limiting. Tokens are stored in `localStorage` for single-operator local use (`60`-min expiry); migrating to `httpOnly; Secure; SameSite` cookies / OS keychain is recommended before any public multi-user SaaS launch.

**7. Is it ready for public multi-tenant SaaS today?**  
No. It is architected and hardened as a **local-first single-operator workstation** with workspace RBAC foundations. Public SaaS hosting requires PostgreSQL, Redis-backed rate limiting, cookie/keychain auth, SMTP/email wiring for contact forms, and external OAuth approvals.

**8. Why are `brand-studio` and the legacy `dashboard` excluded?**  
`apps/dashboard` (`:3001`) is an archived Phase 01 UI superseded by Studio (`:3002`). `apps/brand-studio` uses `@hatch/space-sdk` in an isolated stack and is excluded pending legal/provenance review. Neither is bundled in the desktop package or buyer claims.

**9. Are UniEraX brand, domains, or other products included?**  
Never. Remaining `@unierax/*` scopes and `com.unierax.creatorengine.desktop` strings are inventoried in `LICENCE_AND_IP_INVENTORY.md` for buyer-neutral renaming after sale.

**10. Snapshot archive vs full git history?**  
We recommend a **clean archive snapshot** of included paths so excluded `brand-studio` commits and legacy UniEraX history do not transfer unnecessarily.

**11. Are support/transition terms included?**  
Not pre-approved in repo docs — documentation handover, walkthrough, and any defect-fix window are negotiated separately in the sale agreement.

**12. Is legal / IP review complete?**  
Engineering SBOMs (`SBOM_*.cdx.json`) and notices (`THIRD_PARTY_NOTICES.md`) are prepared, **not** legal advice. Buyer/seller counsel should review `ctranslate2` vendor DLLs, `opencv-python` LGPLv2.1 DLLs, FFmpeg posture, and final IP assignment wording.
