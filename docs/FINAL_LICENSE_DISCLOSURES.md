# Creator Engine — Final Third-Party Licensing Clearance Assessment (`docs/FINAL_LICENSE_DISCLOSURES.md`)

**Assessment Date:** 2026-12-16  
**Validated Against:** `SBOM_RELEASE_RC1.cdx.json` (`358` components), `SBOM_PYTHON.cdx.json` (`81`), `SBOM_NODE.cdx.json` (`611`), `SBOM_MEDIA_RUNTIME.cdx.json` (`12`), `docs/THIRD_PARTY_NOTICES.md`, and host `ffmpeg N-128227`.  
**Legal Principle:** Automated SBOM scans establish technical facts, **NOT final legal clearance**. Swapping GPL to LGPL FFmpeg eliminates strong copyleft source-sharing triggers on linked tools, **but does not automatically resolve dynamic-linking attribution or codec patent licensing**.

---

## Complete Component-by-Component Legal & Transfer Classification (Section 13)

| Component / Category | Verified License & Technical Obligation | Current Day 13 Classification | Buyer / Seller Action Required |
| :--- | :--- | :---: | :--- |
| **1. Host Dev `ffmpeg` & `ffprobe` (`N-128227` BtbN)** | `GPL-3.0-or-later` (`--enable-gpl --enable-version3 --enable-libx264 --enable-libx265`) | **Restricted from Distribution** (`CB-01`) | Excluded completely from release archive. Production runtime must supply `--disable-gpl --disable-nonfree` LGPLv2.1+ FFmpeg (`MEDIA_REQUIRE_LGPL=true`). |
| **2. GPL Codecs (`libx264`, `libx265`)** | `GPL-2.0-or-later` | **Restricted from Distribution** (`CB-01`) | Disabled via default env `MEDIA_ALLOW_GPL_CODECS=false`. |
| **3. H.264 / H.265 / AAC Patents** | Standard patent pools (Via LA / MPEG-LA) | **Pending Professional Legal Review** (`CB-02`) | Default deliverable pipeline exports royalty-free **WebM (`libvpx-vp9` + `libopus`)** (`demo_vertical_9x16.webm`); commercial MP4/H.264 distribution requires counsel patent review. |
| **4. Cisco OpenH264 (`libopenh264`)** | `BSD-2-Clause` source / Cisco Binary License EULA | **Pending Professional Legal Review** (`CB-02`) | Commercial binary distribution under Cisco patent-covered terms requires runtime download of Cisco's unmodified official binary. |
| **5. OpenCV (`opencv-python 5.1.0.95`)** | `Apache-2.0` wrapper + bundled `opencv_videoio_ffmpeg510_64.dll` (`LGPL/GPL` notices) | **Pending Professional Legal Review** (`CB-03`) | Source-only install keeps PyPI install on buyer; frozen Docker/binary shipping requires counsel verification of `cv2/LICENSE-3RD-PARTY.txt` notice compliance. |
| **6. PyAV (`av 19.0.2`)** | `BSD-3-Clause` wrapper + bundled LGPLv2.1+ `libav` (`libvpx`/`libopus`/`libdav1d`/`libSvtAv1Enc`) | **Pending Professional Legal Review** (`CB-03`) | Must retain LGPLv2.1+ notices & relinkable shared-lib compliance if redistributing binary Python wheels inside buyer containers. |
| **7. Faster-Whisper (`1.2.1`) + CTranslate2 (`4.9.0`)** | `MIT` + vendor redistributable binaries (`cudnn64_9.dll`, `libiomp5md.dll`) | **Pending Professional Legal Review** *(Optional Extra, `CB-03`)* | Kept out of core `apps/api/requirements.txt` as optional commented extra; container distribution bundling NVIDIA/Intel DLLs requires vendor EULA check. |
| **8. PySceneDetect (`0.7.3`)** | `BSD-3-Clause` | **Transferable Under Existing Conditions** | Retain BSD-3-Clause attribution in `THIRD_PARTY_NOTICES.md`. |
| **9. Core Backend & Frontend OSS (`FastAPI`, `React`, `Vite`, `SQLAlchemy`, `httpx`, `numpy`, `Lucide`, etc.)** | `MIT` / `ISC` / `BSD-3` / `Apache-2.0` (`npm audit: 0 vulns`) | **Transferable Under Existing Conditions** | Preserve upstream copyright notices (`docs/THIRD_PARTY_NOTICES.md`). |
| **10. `jszip` (`3.10.1`/`3.10.2` legacy dashboard)** | Dual `(MIT OR GPL-3.0-or-later)` | **Transferable Under Existing Conditions** (`CB-06`) | Explicitly elect `MIT` option and retain MIT header. |
| **11. `certifi` / `tqdm` / `lightningcss`** | `MPL-2.0` (`lightningcss` is build/legacy CSS only) | **Transferable Under Existing Conditions** | Unmodified MPL-2.0 components; source-availability notices documented cleanly. |
| **12. AI Model Weights & Cloud APIs** | Optional external `Ollama` (`Llama`/`Mistral` weights) / `OpenAI` / `Google Gemini` terms | **Transferable Under Buyer Config** | Zero weights bundled in archive (`0` MB `.pt`/`.gguf` shipped); Buyer establishes own provider/weight compliance when enabling optional generative modes. |
| **13. Hatch-Origin Code (`apps/brand-studio/`)** | Unverified Hatch Terms / Legacy (`@hatch/space-sdk`) | **Pending Ownership Verification / Restricted (Quarantined `CB-04`)** | 100% excluded from Schedule A, release ZIP, and `SBOM_RELEASE_RC1.cdx.json`. |
| **14. Fonts, Icons, Images, Templates & Sample Media** | System typography + `Lucide` (`ISC`) + Original procedural SVGs & authored JSON templates (`0` Unsplash/Google Fonts hotlinks) | **Verified Technical Obligations / Transferable** | Clean of third-party stock copyright encumbrances (`CB-05` applies to proprietary templates). |
| **15. AI-Assisted Development Output** | Authored/verified cleanly inside UniEraX engineering sessions (`aa68e00..HEAD`) | **Pending Professional Legal Review (`CB-05` + Copyright Guidance)** | Counsel verifies human-authorship selection/arrangement & clean-room warranty language in APA Schedule. |
