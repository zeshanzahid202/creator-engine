# Licensing & SBOM Compliance Summary (`CycloneDX 1.5`)

- **Clean-Room Release SBOM:** [`SBOM_RELEASE_RC1.cdx.json`](../../SBOM_RELEASE_RC1.cdx.json) (`358` components — excludes all `346` quarantined `apps/brand-studio` packages; checksum verified in `RELEASE_MANIFEST_v1.0.0-RC.1.json`)
- **Granular Ecosystem SBOMs:**
  - `SBOM_PYTHON.cdx.json`: `81` Python distributions
  - `SBOM_NODE.cdx.json`: `611` total (`265` root workspace + `346` isolated `apps/brand-studio`)
  - `SBOM_MEDIA_RUNTIME.cdx.json`: `12` binary runtime & codec/DLL entries
- **Third-Party Attribution:** [`THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md) preserves notices and documents dual-license MIT selection for `jszip`.
- **Unresolved Distribution Gates:** Host `BtbN.FFmpeg.GPL` binary (`GPLv3`), H.264/AAC patent evaluation (`libx264`/`libopenh264`), and bundled native Python DLL wheels (`opencv`, `PyAV`, `ctranslate2`) — documented transparently in [`docs/COMMERCIAL_BLOCKERS.md`](../../docs/COMMERCIAL_BLOCKERS.md).
