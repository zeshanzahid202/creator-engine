# Creator Engine — Dedicated Acquisition Landing Page (`acquisition/22-landing-page/`)

**Classification:** Public / Stage 1–2 Buyer Showcase (Zero source code leakage, zero fake forms, zero private DB paths)  
**Target Purpose:** Present Creator Engine strictly as an **independently transferable creative automation & IP acquisition asset** (`v1.0.0-RC.1`), NOT a retail SaaS subscription site.

---

## 1. Module Contents
- [`index.html`](index.html) — Semantic HTML5 acquisition landing page covering Hero, Product Overview, Core Technology, Creative Studios (honest implemented vs partial flags), Interactive Sanitized JSON Reflow & BrandDNA Playground, Creative Output Gallery, Simplified Non-Confidential Architecture SVG, Buyer Opportunities, Acquisition Package, 8-Question FAQ, and Honest Contact Policy section.
- [`styles.css`](styles.css) — Enterprise dark/light accessible design tokens (`#0F1419` / `#7650D7` / `#49D5DF`), responsive desktop/tablet/mobile grids, subtle transition timing (`prefers-reduced-motion` compliant).
- [`app.js`](app.js) — Client-side theme toggle, live sanitized SceneGraph/BrandDNA/QualityGate interactive demonstration (runs deterministically in browser memory with zero backend exposure), and honest inquiry handler (`mailto:` / copy-to-clipboard template without pretending an unconfigured SMTP server exists).
- [`assets/`](assets/) — Original vector mark (`creator-engine-mark.svg`), authentic captured screenshots, and verified export samples copied safely from clean-room demo runs.

---

## 2. Local Preview (Do NOT Deploy Publicly Without Owner Authorization)
```powershell
python -m http.server 4173 --bind 127.0.0.1 --directory acquisition/22-landing-page
```
Then visit `http://127.0.0.1:4173`. Static build requires zero `npm install` or external network calls.

---

## 3. Sanitization Verification & Free Hosting Instructions (Hold Until Owner Approval)
- **Verified Sanitized Content:** Contains zero internal reserve prices (`VALUATION_REPORT.md` excluded), zero source code, zero local file paths, zero credentials, and zero unconfigured SMTP promises (`0` console errors, `0` broken images verified Day 9).
- **PKR 0 Static Deployment Options (When Owner Authorizes Public Launch):**
  - **Cloudflare Pages / Netlify Drop / GitHub Pages (Private Repo Deploy):** Upload/publish ONLY the `acquisition/22-landing-page/` folder as a standalone static root (never expose parent `engines/`, `apps/api/`, or `acquisition/14..19/`/`27..33/` folders). Configure `Contact` inquiry mailto/channel only after dedicated acquisition inbox DNS (`SPF`/`DKIM`/`DMARC`) is live.
