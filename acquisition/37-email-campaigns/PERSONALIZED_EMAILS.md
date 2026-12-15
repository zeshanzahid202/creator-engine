# Creator Engine — International Email Campaigns & Legal Compliance Audit

**CRITICAL HOLD NOTICE:** Zero outbound messages have been sent (`COMMERCIAL_READINESS_DECISION = NOT READY — CRITICAL BLOCKERS`). Every draft below remains **UNSENT** until:
1. `CB-01 / CB-03 / CB-05` legal clearances are signed.
2. Corporate sending domain **SPF**, **DKIM**, and **DMARC** records + dedicated corporate mailbox + CAN-SPAM physical address are configured.
3. Explicit owner approval is logged in `acquisition/45-outreach-approvals/PILOT_APPROVAL_QUEUE.csv`.

---

## PART I: International Commercial Email Compliance & Deliverability Audit (Section 9)

### 1. Multi-Jurisdiction B2B Lawful Basis (`Verified 2025–2026 Sources`)
- **United States (`CAN-SPAM Act`):** Opt-out model applies equally to B2B and B2C. Requires accurate `From`/`Reply-To` headers, non-deceptive subject lines matching body content, a valid physical postal address, and a clear free opt-out honored within `10 business days` (`$53,088` statutory civil penalty cap per violation).
- **United Kingdom (`UK GDPR + PECR`):** Cold B2B email to **corporate subscribers** (Ltd/LLP corporate addresses) is permitted under PECR without prior opt-in **only** when role-relevant and backed by a documented UK GDPR Legitimate Interests Assessment (`LIA`) + instant opt-out. Sole traders / personal addresses (`@gmail.com`) are strictly prohibited (`£500K–£17.5M` penalty exposure).
- **European Union (`EU GDPR Art. 6(1)(f) + National ePrivacy`):**
  - *Netherlands, France, Sweden, Spain, Ireland, Norway (EEA):* Permitted for role-relevant corporate B2B outreach backed by a documented `LIA`, clear sender identity, data-source transparency, and instant global opt-out.
  - **Germany (`UWG Section 7` — CRITICAL STRICT HOLD):** German courts strictly prohibit unsolicited B2B cold email without **prior explicit consent** (double opt-in) outside narrow existing customer relationships. **All German prospects (`censhare`, `Kittl`, `Pitch.com`, `Serviceplan`, `Filestage`) are placed on `HOLD_COMPLIANCE_CONSENT_REQUIRED` — use official web inquiry forms or LinkedIn/warm intros only after legal review.**
- **Canada (`CASL`):** Strict **Opt-In** law (`$10M CAD` corporate liability). Cold scraping/guessing business emails is unlawful. Only permitted with express consent OR narrow **conspicuous publication implied consent** (recipient email explicitly published on corporate site without "no unsolicited email" notice AND strictly relevant to recipient role) + 60-day valid sender address + 10-day opt-out.
- **Suppression & Technical Deliverability (`Pre-Send Checklist`):** Configure isolated acquisition subdomain (e.g., `outreach.<verified-domain>`), valid `SPF` + `2048-bit DKIM` + `DMARC p=quarantine/reject`, `<= 15–20` manual personalized sends/day, bounce auto-removal, and global opt-out sync with `acquisition/40-outreach-automation/suppression_list.csv`.

---

## PART II: Personalized Pilot Batch Outreach Drafts (`80–150 Words`, Pilot Slots `#1–#15`)

*Standard Follow-Up Cadence (Halted immediately upon decline/opt-out):* **Day 0 Initial -> Day 4–5 Brief Value Note -> Day 10–12 Technical Architecture Context -> Day 18–21 Respectful Close-Out.** Zero attachments in initial touch.

### Pilot #1 — Frontify (`CH` | `hello@frontify.com` | **Target:** Roger Dudler, Founder & CEO)
- **Subjects:** (1) `Creator Engine IP: Executable BrandDNA & SceneGraph fit for Frontify` | (2) `Extending Frontify brand portals beyond TwicPics into governed campaigns` | (3) `Clean-room BrandDNA QualityGate codebase — build-vs-buy inquiry`
- **Day 0 Initial (`~118 words`):**
  > Hi Roger,
  >
  > I've followed Frontify's evolution from digital guidelines into programmable media workflows with TwicPics.
  >
  > At UniEraX, we're offering the exclusive software and IP acquisition of **Creator Engine (`v1.0.0-RC.1`)** — an independent, clean-room codebase (`144` core files, `24.5K` LOC) engineered to turn static brand rules into automated multi-format campaign execution.
  >
  > Beyond passive portals, Creator Engine pairs machine-readable `BrandDNA QualityGate` (`WCAG`, fonts, safe zones, restricted words) with a shared Python/TS `SceneGraph` 4-ratio reflow studio and persistent 7-step Campaign DAG (`SVG/PNG/PDF/WAV/WebM`). Note transparently: it is pre-revenue (`$0 ARR`) and structured strictly as a strategic tech/IP tuck-in rather than a standalone SaaS.
  >
  > Open to a 15-minute live sandbox demo to explore fit for Frontify?
  >
  > Best regards, `[Founder_Name] | UniEraX | [Postal_Address] | Reply "opt out" to stop.`

### Pilot #2 — Bynder (`NL` | `https://www.bynder.com/en/contact/` | **Target:** Bob Hickey CEO / Peter-Paul Houtman CTO / Dominique LeBlond CPO)
- **Subjects:** (1) `Lightweight BrandDNA & CSV Batch Studio IP fit for Bynder` | (2) `Clean-room SceneGraph + QualityGate tuck-in inquiry` | (3) `Accelerating mid-market Content Workflow automation at Bynder`
- **Day 0 Initial (`~112 words`):**
  > Hi Dominique / Peter-Paul,
  >
  > Following Bynder's modular Content Workflow and Studio expansion after GatherContent, I wanted to share an exclusive software IP acquisition opportunity.
  >
  > **Creator Engine (`v1.0.0-RC.1`)** is a clean-room TypeScript/React + FastAPI creative automation stack (`SceneGraph v1.0` 4-ratio reflow, deterministic `BrandDNA QualityGate`, 7-step Campaign DAG, CSV `BatchEngine`, and verified SVG/PNG/PDF/WAV/WebM exports). Built explicitly as a transferable core engine (`Option B` carve-out or full clean-room stack), it can sit directly atop existing DAM taxonomies without heavy per-render vendor dependencies.
  >
  > Could I share our 1-page non-confidential Executive Brief or run a 15-minute sandbox walkthrough? `[Founder_Name] | UniEraX`

### Pilot #3 — Smartly.io (`FI` | `press@smartly.io` / `smartly.io/contact` | **Target:** Laura Desmond CEO / Corp Dev)
- **Subjects:** (1) `Clean-room BrandDNA QualityGate & multi-format SDK tuck-in for Smartly` | (2) `Extending Smartly creative governance beyond paid social` | (3) `Exclusive creative automation codebase inquiry`
- **Day 0 Initial (`~110 words`):**
  > Hi [Name],
  >
  > Given Smartly's history of acquiring focused creative AI and automation platforms like Viralspace.ai and Ad-Lib.io, I'm reaching out privately regarding **Creator Engine (`v1.0.0-RC.1`)**.
  >
  > It is a pre-revenue (`$0 ARR`), independently transferable codebase unifying deterministic `BrandDNA QualityGate` checks, shared Python/TS `SceneGraph` layout reflow (`1:1`, `4:5`, `9:16`, `16:9`), persistent 7-step Campaign DAGs, and provider-agnostic AI routing (`deterministic` / `Ollama` / `BYOK` / `Gemini`) exporting verified PNG/SVG/PDF/WAV/WebM packs.
  >
  > Would your product or corporate development team like a concise 1-page architecture brief or private sandbox demo? `[Founder_Name] | UniEraX`

### Pilot #4 — Cloudinary (`US` | `info@cloudinary.com` | **Target:** Tal Lev-Ami CTO / Nadav Soferman CPO / Itai Lahan CEO)
- **Subjects:** (1) `Interactive SceneGraph Canvas + BrandDNA UI upstream of Cloudinary APIs` | (2) `Following Indivio: Turnkey React Creative Studio IP for Cloudinary` | (3) `Clean-room BrandDNA + Campaign DAG acquisition inquiry`
- **Day 0 Initial (`~114 words`):**
  > Hi Tal / Nadav,
  >
  > Cloudinary owns the gold standard in programmable media delivery and added dynamic video with Indivio. We built the complementary front-of-pipeline authoring and governance layer and are offering it via exclusive IP acquisition.
  >
  > **Creator Engine (`v1.0.0-RC.1`)** includes a React 18 interactive `SceneGraph v1.0` studio (`169 kB` initial JS), machine-readable `BrandDNA QualityGate` checks, 7-step Campaign DAG orchestration, and CSV batch substitution — engineered with 1:1 Python/TS contract parity (`48` passing tests, CycloneDX 1.5 BOM).
  >
  > Would an isolated 15-minute engineering demo interest your product architecture team? `[Founder_Name] | UniEraX | [Postal_Address] | Opt-out reply honored immediately.`

### Pilot #5 — Papirfly (`NO` | `https://www.papirfly.com` | **Target:** Walter Leicher CEO / Max Sihvonen COO)
- **Subjects:** (1) `Clean-room BrandDNA QualityGate & audio/video timeline IP for Papirfly` | (2) `Modernizing multi-market brand template compliance across Papirfly` | (3) `Transferable creative automation stack inquiry`
- **Day 0 Initial (`~105 words`):**
  > Hi Walter,
  >
  > Following Papirfly's multi-brand platform consolidation across Adgistics, Keepeek, and BrandMaster, I'm reaching out regarding the exclusive acquisition of **Creator Engine (`v1.0.0-RC.1`)**.
  >
  > Creator Engine is a self-hostable TypeScript + Python/FastAPI stack unifying executable `BrandDNA v1.0` guardrails, deterministic 4-ratio `SceneGraph` reflow, `BYOK/Ollama` brand copy workflows, and FFmpeg WAV/WebM timeline composition — cleanly scoped with `0` parent-company dependencies.
  >
  > Happy to arrange a brief private demo or send our 1-page technical brief if relevant to your 2026 roadmap. `[Founder_Name] | UniEraX`

### Pilots #6–#15 & Ranks #16–#25 Concise Tailored Campaign Matrix
All remaining Top 25 prospects inherit the verified 80–150 word structure below tailored strictly to their verified M&A & product hook from `TOP_10_BUYER_BRIEFS.md`:
- **#6 The Brandtech Group (`US`):** Focus on white-label `OLIVER` client portals + deterministic `QualityGate` complementing `Pencil` (`CAN-SPAM` compliant).
- **#7 Canto (`US`, `info@canto.com`):** Focus on pairing `Image Relay` PIM feeds + `Canto` collections with `CSV BatchEngine` & `DesignCanvasStudio` (`CAN-SPAM`).
- **#8 Channable (`NL`):** Focus on converting Channable e-commerce feeds into `SceneGraph` 4-ratio banners & WebM ads after `Metrion`/`Producthero` (`EU GDPR LIA`).
- **#9 Cimpress / Vista (`IE/Global`):** Focus on `BrandDNA QualityGate` pre-flighting + deterministic `PDF 1.4`/`SVG 1.1` SMB brand kits (`IE/EU LIA`).
- **#10 Photoroom (`FR`, `help@photoroom.com`):** Reference May 2025 `GenerateBanners` tuck-in; propose multi-page `WorkflowDAG`, PDF & WAV/WebM timeline layer (`FR LIA`).
- **#11 Vendasta (`CA`, `vendasta.com/contact`):** **CASL Check First** (use corporate contact form rather than cold scraping); pitch turnkey white-label Marketplace creative suite (`Option C`).
- **#12 Fotoware (`NO`):** Pitch interactive `SceneGraph` Studio & `BrandDNA` atop `Fotoware Alto`/`Picturepark` (`EEA LIA`).
- **#13 WoodWing (`NL`):** Pitch `SceneGraph PDF/SVG/PNG` & `QualityGate` complement to `Qonqord`/`Omnidocs` workflows (`NL LIA`).
- **#14 Acquia (`US`):** Pitch deterministic WCAG contrast (`16.61:1` verified) + `SceneGraph` creation linking `Widen DAM` & `Monsido` accessibility (`CAN-SPAM`).
- **#15 Lytho (`US/NL`):** Pitch connecting Lytho intake & approvals directly to live `SceneGraph` authoring & CSV batch generation (`CAN-SPAM` / `NL LIA`).
- **Ranks #16–#25 (`MediaValet [CA CASL Hold]`, `Webflow`, `HubSpot`, `Media.Monks`, `PhotoShelter`, `Canva`, `Sitecore`, `Aprimo`, `Ceros`, `Optimizely`):** Tailored 100-word templates aligned identically to `BUYER_PROPOSALS.md` Hypotheses #16–#25 and routed through `outreach_engine.py` compliance gates.

### Follow-Up Templates (Standard Across Authorized Wave-1)
- **Day 4–5 Follow-Up:** *"Hi [Name], brief follow-up on my note regarding Creator Engine (`v1.0.0-RC.1`). Happy to share our 1-page non-confidential Executive Brief (PDF) covering `BrandDNA QualityGate` and `SceneGraph` reflow benchmarks — zero obligation if timing isn't aligned. — [Founder]"*
- **Day 10–12 Technical Note:** *"Hi [Name], sharing one concrete benchmark: Creator Engine passes `48` automated integration/security/soak tests (`7.01 MB` traced render RAM, CycloneDX 1.5 BOM) and runs locally or in cloud without external SaaS credit fees. Should I coordinate with someone on your Product or Corp Dev team instead? — [Founder]"*
- **Day 18–21 Final Close-Out:** *"Hi [Name], closing the loop so I respect your inbox. Should [Company] explore build-vs-buy accelerators for brand-governed creative automation later on, feel free to reply anytime. Reply 'opt out' and I will remove this thread permanently. — [Founder]"*
