# Creator Engine — Consolidated External & Internal Source Register

**Research Date:** 2026-12-15  
**Owner:** UniEraX  
**Standard:** Every external market statistic, competitor capability/pricing fact, comparable transaction, marketplace fee, and buyer profile in the Day 8 Commercial Data Room maps strictly to verified repository files or live web-search outputs accessed on `2026-12-15`. Where publication dates or private terms were not publicly disclosed, they are marked `Undisclosed` or `Not Disclosed`.

---

## 1. Internal Engineering Evidence Sources (`v1.0.0-RC.1`)

| Source ID | Repository Path | Verified Scope |
| :---: | :--- | :--- |
| **INT-01** | `docs/FINAL_PRODUCT_AUDIT.md` | P0–P3 blockers and 18-module audit (`apps/studio`, `apps/api`, `engines/`, `packages/`) |
| **INT-02** | `docs/FINAL_TEST_REPORT.md` | `48 passed, 1 skipped` pytest, 4 Vite builds, `6/6` TypeScript, `93/93` JS runner, Scenarios A–D |
| **INT-03** | `docs/PERFORMANCE_BENCHMARKS.md` | Day 5->7 benchmark latencies, `7.01 MB` traced render RAM, bundle chunk sizes, 10-run soak |
| **INT-04** | `docs/INTELLECTUAL_PROPERTY_REGISTER.md` | Clean-room ownership vs OSS vs Hatch quarantine vs pending counsel items |
| **INT-05** | `docs/COMMERCIAL_BLOCKERS.md` | `CB-01..CB-07` commercial licensing, FFmpeg GPLv3, H.264/OpenH264, DLLs, IP deed |
| **INT-06** | `docs/BUYER_HANDOVER_GUIDE.md` | Architecture layers, Alembic `0001..0003` (`39` tables), extension points, tech debt |
| **INT-07** | `docs/SECURITY_HARDENING_REPORT.md` | Argon2id, RBAC, traversal safety, `0` npm vulns, `0` repo secret hits |
| **INT-08** | `RELEASE_MANIFEST_v1.0.0-RC.1.json` & `SBOM_RELEASE_RC1.cdx.json` | Clean-room RC inventory (`335` included, `36` excluded, `358` CycloneDX 1.5 components) |
| **INT-09** | Repository LOC Count (`2026-12-15`) | Clean-room core (`studio`, `api`, `worker`, `engines`, `packages`, `database`, `tests`, `scripts`): `144` code files, `24,554` LOC |

---

## 2. Global Market Intelligence Sources (Accessed `2026-12-15`)

| Source ID | Publisher / Domain | Topic Supported | Pub Window | Confidence | Reference Link |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **MKT-01** | Growth Market Reports (`growthmarketreports.com`) | Creative Automation & AI-Driven Ad Creatives sizing & CAGR | 2024–2026 | Medium *(Aggregator)* | [growthmarketreports.com](https://www.growthmarketreports.com) |
| **MKT-02** | DataIntelo (`dataintelo.com`) | Creative automation software ($3.68B–$5.5B+) & Brand management ($8.3B) forecasts | 2024–2026 | Medium *(Aggregator)* | [dataintelo.com](https://dataintelo.com) |
| **MKT-03** | Fortune Business Insights (`fortunebusinessinsights.com`) | Marketing automation ($8.14B–$8.44B 2026) & CMP ($1.2B–$1.3B, 7.38% CAGR) | 2025–2026 | Medium-High | [fortunebusinessinsights.com](https://www.fortunebusinessinsights.com) |
| **MKT-04** | Grand View Research (`grandviewresearch.com`) | Marketing automation, DAM ($6.2B–$6.6B 2026), Generative AI in Content ($26B -> $80.1B, 32.5% CAGR), Video editing | 2024–2026 | Medium-High | [grandviewresearch.com](https://www.grandviewresearch.com) |
| **MKT-05** | MarketsandMarkets (`marketsandmarkets.com`) | AI Workflow & Process Orchestration ($11.03B–$14.03B) & Brand management market | 2025–2026 | Medium-High | [marketsandmarkets.com](https://www.marketsandmarkets.com) |
| **MKT-06** | Grand View / Technavio / Straits Research / Mordor | DAM CAGR (`15.1%–24.4%`), CMP growth (`7.38%`), Video Editing (`5.2%–8.7%` core) | 2024–2026 | Medium | [technavio.com](https://www.technavio.com) / [straitsresearch.com](https://www.straitsresearch.com) / [mordorintelligence.com](https://www.mordorintelligence.com) |
| **MKT-07** | Precedence Research & Market.us | AI Content Generation (AIGC) & AI Art/Creative generation CAGR (`21.9%–26.5%`) | 2025–2026 | Medium | [precedenceresearch.com](https://www.precedenceresearch.com) / [market.us](https://market.us) |
| **MKT-08** | Cloudinary (`cloudinary.com`) & Gartner (`gartner.com`) | Enterprise DAM adoption, AI metadata/localization demand | 2024–2026 | High | [cloudinary.com](https://cloudinary.com) / [gartner.com](https://www.gartner.com) |

---

## 3. Competitor Intelligence Sources (Accessed `2026-12-15`)

| Source ID | Domain / Vendor | Coverage | Confidence |
| :---: | :--- | :--- | :---: |
| **CMP-01** | `canva.com`, `klap.app` | Canva Pro (~$14.99/mo), Magic Studio, Magic Switch, Enterprise template locking | High |
| **CMP-02** | `adobe.com`, `creatify.ai` | Adobe Express (~$9.99/mo), Firefly, GenStudio ecosystem integration | High |
| **CMP-03** | `figma.com` | Figma pricing ($12–$45+/mo), Figma AI, component tokenization, Figma Weave | High |
| **CMP-04** | `pexo.ai`, `klap.app` | CapCut (~$7.99–$9.99/mo Pro), VEED ($12+/mo), Descript ($12–$16/mo) | Medium-High |
| **CMP-05** | `celtra.com`, `g2.com`, `softwarefinder.com` | Celtra enterprise creative automation, custom pricing, DCO limitations | High |
| **CMP-06** | `bannerbear.com`, `apis.io` | Bannerbear ($49–$299+/mo), API credit cap limitations | High |
| **CMP-07** | `creatomate.com`, `plainlyvideos.com`, `json2video.com` | Creatomate ($54–$129+/mo), JSON/template video limitations | High |
| **CMP-08** | `smartly.io`, `brandeploy.io`, `cape.io` | Smartly.io (2%–5% ad spend, ~$4K–$5K+/mo mins), social-first execution | High |
| **CMP-09** | `trypencil.com`, `soku.ai` | Pencil AI ($14–$55+/mo / custom Pro), credit consumption mechanics | High |
| **CMP-10** | `frontify.com`, `bynder.com`, `brault.app` | Frontify (~$42K median annual MAU contract), Bynder (~$30K–$150K+/yr) | High |
| **CMP-11** | `abyssale.com`, `rocketium.ai`, `chili-publish.com`, `marpipe.com` | Abyssale ($12+/seat), Rocketium ($49–$500+/mo), CHILI GraFx white-label, Marpipe, Hunch, Storyteq | High |
| **CMP-12** | `eesel.ai`, `futurepedia.io`, `contentforce.ai` | Jasper ($59–$69/mo/seat single-seat Pro cap), Typeface enterprise setup/guardrails | Medium-High |

---

## 4. Comparable M&A Transactions & Marketplace Sources (Accessed `2026-12-15`)

| Source ID | Publisher / Company Source | Transaction / Marketplace Fact | Confidence |
| :---: | :--- | :--- | :---: |
| **TXN-01** | Adobe (`adobe.com`), European Commission / UK CMA | Adobe/Figma $20B agreement (Sep 2022), terminated Dec 2023 ($1B breakup fee); Adobe/Topaz Labs (Jun 2026, undisclosed) | High |
| **TXN-02** | Forbes AU (`forbes.com.au`), TechCrunch, Silicon Republic | Canva acquisitions: Kaleido (Feb 2021, undisclosed), Flourish (Feb 2022, undisclosed), Affinity/Serif (Mar 2024, ~$380M / £300M), Leonardo.ai (Jul 2024, undisclosed cash/stock) | High |
| **TXN-03** | Medium / Multiples / Press | Figma IPO (Jul 2025) & acquisitions: Weavy (Oct 2025, reported ~$200M+), Flipbook/Common Knowledge (Sep 2026) | Medium-High |
| **TXN-04** | Bynder (`bynder.com`), Smartsheet (`smartsheet.com`), Frontify (`frontify.com`) | Bynder/GatherContent (Mar 2022); Smartsheet/Brandfolder ($155M, Sep 2020) & Outfit; Frontify/TwicPics | High |
| **TXN-05** | Photoroom / Tech.eu (`tech.eu`), Appier (`appier.com`), Cloudinary (`cloudinary.com`) | Photoroom/GenerateBanners (May 2025, undisclosed); Appier/AdCreative.ai (Feb 2025, $38.7M); Cloudinary/Indivio (Jan 2022, undisclosed) | High |
| **TXN-06** | Brandtech Group (`thebrandtechgroup.com`), Digiday (`digiday.com`), Marketing Dive | Brandtech/Pencil (Jun 2023, undisclosed; $2.8M prior seed) & Brandtech/Jellyfish (Jun 2023, undisclosed) | High |
| **TXN-07** | Sprout Social, Bending Spoons, Hootsuite, Symphony Technology Group | Sprout Social/Tagger Media ($140M, Aug 2023) & NewsWhip ($55M+ earnouts, Jul 2025); Bending Spoons/Vimeo ($1.38B all-cash, Sep 2025); STG/MediaValet (~C$80M, Apr 2024); WebPros/SocialBee (Aug 2024); SE Ranking/Planable (Aug 2025) | High |
| **TXN-08** | Smartly.io, Channable, WoodWing, PhotoShelter, Optimizely, Contentstack | Smartly/Ad-Lib.io (2022) & INCRMNTAL (2026); Channable/WakeupData (2024), Producthero (2025), Metrion (2026); PhotoShelter/Third Light (Mar 2024); Webflow/GSAP (2024) & Vidoso.ai (2026) | High |
| **MKTPL-01** | Acquire.com (`acquire.com`), Surges (`surges.co`), GetLaunchList | Acquire.com listing ($25–$100/mo) + 6%–8% closing fees; favors revenue-backed SaaS | High |
| **MKTPL-02** | Flippa (`flippa.com`), Empire Flippers (`empireflippers.com`), Quiet Light, FE Intl, Tiny, Boopos | Flippa (~$29+ listing, 5%–10% success fee, accepts pre-revenue code/starter assets); Empire Flippers ($24K+/yr profit min, 15%/8%/2.5%); Quiet Light/FE Intl/Tiny/Boopos require historical revenue/profit; Founderpath 2024–2026 private micro-SaaS 3x–4x median applies ONLY to revenue-generating SaaS | High |

---

## 5. Buyer Profile Sources (Accessed `2026-12-15`)
All 60+ companies in `acquisition/15-buyer-research/BUYER_DATABASE.csv` derive their official websites, HQs, approximate employee bands, documented acquisitions, and public business contact URLs/emails strictly from company press rooms, investor-relations pages (`salesforce.com`, `shopify.com`, `adobe.com`, `canva.com`, `frontify.com`, `smartly.io`, `bynder.com`, `canto.com`, `cloudinary.com`, `papirfly.com`, `tiny.com`, `saas.group`, `sureswiftcapital.com`, etc.), and public profiles (`pitchbook.com`, `tracxn.com`, `wikipedia.org`, `dealroom.co`, `tech.eu`). Zero private emails, scraped personal data, or unverified leadership claims are stored.
