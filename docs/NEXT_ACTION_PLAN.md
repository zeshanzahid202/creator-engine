# Creator Engine — Immediate Owner Action Plan & Contingency Roadmap (`docs/NEXT_ACTION_PLAN.md`)

**Program Closure Date:** **2026-12-16 (End of 14-Day Build-to-Sell Program)**  
**Current Spend:** **`PKR 0`**  
**Execution Principle:** The scheduled 14-day internal engineering & preparation program stops cleanly here. **Do not generate additional internal planning phases.** Next progress requires executing the concrete real-world business, legal, tax, and outreach actions below.

---

## Step-by-Step Real-World Owner Action Checklist (Ordered by Dependency)

### Action 1 — Legal Ownership & Entity Authority Clearance (`Unblocks CB-05 & Closing`)
- [ ] Verify **UniEraX** legal registration status (Sole Proprietorship / SECP `SMC-Pvt Ltd` / `Pvt Ltd`) and ensure bank account title matches exact selling entity name.
- [ ] Retain local corporate/IP counsel to execute written **Founder-to-Entity IP Assignment Deed & Clean-Room Affidavit (`CB-05`)**, plus finalize **Schedule B exclusions** shielding `UniEraX`, `Business OS`, `OneCity`, `Q-SAFE`, and `AIX-500`.
- [ ] Obtain brief written legal check covering **`CB-01..03`** (`LGPLv2.1+` FFmpeg replacement posture, `opencv-python`/`av` bundled DLL notices, and keeping `WebM VP9/Opus` default over patent-encumbered `H.264/AAC`).

### Action 2 — Pakistan Tax, PSEB & Foreign Exchange Desk Pre-Clearance (`Unblocks Settlement`)
- [ ] Confirm active **PSEB** registration & **FBR Active Taxpayer List (`ATL`)** standing (`Section 114`).
- [ ] Request written Pakistani Chartered Accountant (CA) opinion confirming whether lump-sum exclusive Creator Engine IP sale under an APA falls under **Section 154A (`0.25%` PSEB / `1%` non-PSEB)** or **movable capital/business asset slab rates**, and prepare treaty/residency docs (`W-8BEN`/`W-8BEN-E`).
- [ ] Pre-brief receiving commercial bank Trade/FX Officer on **SBP `EPD Circular Letter No. 07`** (`>$25,000` Form "R" threshold, `e-PRC` generation, and `Escrow.com` vs Law-Firm SWIFT wire compatibility).

### Action 3 — Outbound Infrastructure & Linux CI LGPL Proof (`Unblocks Wave-1 Outreach`)
- [ ] Provision dedicated corporate sending email & domain with passing **`SPF`, `DKIM`, and `DMARC`** records + valid physical business postal address (`CAN-SPAM` / `GDPR` / `CASL`).
- [ ] Run one clean Linux/Docker build passing `MEDIA_REQUIRE_LGPL=true` against `--disable-gpl --disable-nonfree` **LGPLv2.1+ FFmpeg** + `pytest` (`48+` pass) + `create_acquisition_demo.py` (`WebM VP9/Opus`) and save log inside `09-Testing-Evidence/`.
- [ ] Review and formally sign off the `15` Wave-1 Pilot buyers in `acquisition/45-outreach-approvals/PILOT_APPROVAL_QUEUE.csv` (`Frontify`, `Bynder`, `Smartly.io`, `Cloudinary`, `Papirfly`, etc.).

### Action 4 — Controlled Execution & Contingency Paths (Section 26)
- **Path A (Authorized Wave-1 Outreach):** Send `15` personalized corporate outreach touches manually or via dry-run-verified `outreach_engine.py`, track real replies inside `BUYER_PIPELINE.csv` (unlocking Day 11 Gate 7), run `Gate V1–V3` fraud checks, host live `127.0.0.1` screenshare demos (`Option C $125K ask` / `$75K–$140K` base / `$50K` floor), and close strictly via escrow/bank-confirmed USD SWIFT wire.
- **Path B (If Exclusives Reject `$50K+` Floor / No Offers After 45 Days):** Do **NOT** fire-sale at `< $50K`. Retain all clean-room IP and onboard **`2–5` real B2B marketing teams/agencies (`$500–$1,000/mo`)** -> prove genuine `$1K–$3K+` MRR -> re-open M&A & `Acquire.com` outreach targeting `$150K–$275K+` (`3x–4x ARR`), or grant a restricted non-exclusive white-label license (`Option E $25K–$45K`) that preserves UniEraX ownership.
