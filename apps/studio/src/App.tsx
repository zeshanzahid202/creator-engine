import React, { useState } from "react";
import { DEFAULT_WHITE_LABEL_CONFIG, PLATFORM_SAFE_ZONES } from "@creator-engine/shared-contracts";
import {
  SCENE_ENGINE_SCHEMA_VERSION,
  SYNTHETIC_SCENE_GRAPH_FIXTURE,
  validateSceneGraph,
} from "@creator-engine/scene-engine";
import {
  BRAND_ENGINE_SCHEMA_VERSION,
  SYNTHETIC_BRAND_DNA_FIXTURE,
  contrastRatio,
  validateBrandDNA,
} from "@creator-engine/brand-engine";
import { CreatorEngineClient } from "@creator-engine/sdk";

type StudioSection = "architecture" | "scene-contract" | "brand-dna" | "media-runtime";

const sdkClient = new CreatorEngineClient({
  baseUrl: "http://127.0.0.1:8000/api/v1",
});

export function App(): React.ReactElement {
  const [section, setSection] = useState<StudioSection>("architecture");
  const sdkMeta = sdkClient.getSdkMetadata(DEFAULT_WHITE_LABEL_CONFIG);
  const validatedScene = validateSceneGraph(SYNTHETIC_SCENE_GRAPH_FIXTURE);
  const validatedBrand = validateBrandDNA(SYNTHETIC_BRAND_DNA_FIXTURE);
  const primaryContrast = contrastRatio(
    validatedBrand.deterministicRules.palette.text_primary,
    validatedBrand.deterministicRules.palette.background
  ).toFixed(2);

  return (
    <main style={{ maxWidth: 980, margin: "0 auto", padding: "32px 24px" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid #2b2e39", paddingBottom: 16 }}>
        <div>
          <h1 style={{ margin: 0, fontSize: 22 }}>{sdkMeta.productName}</h1>
          <p style={{ margin: "4px 0 0", fontSize: 13, color: "#9698af" }}>
            {DEFAULT_WHITE_LABEL_CONFIG.tagline} — Clean-Room Unified Shell v{sdkMeta.sdkVersion}
          </p>
        </div>
        <span style={{ fontSize: 12, padding: "4px 10px", borderRadius: 999, background: "#191b24", border: "1px solid #2b2e39" }}>
          SceneGraph v{SCENE_ENGINE_SCHEMA_VERSION} · BrandDNA v{BRAND_ENGINE_SCHEMA_VERSION}
        </span>
      </header>

      <nav style={{ display: "flex", gap: 8, marginTop: 20 }}>
        {(["architecture", "scene-contract", "brand-dna", "media-runtime"] as const).map((tab) => (
          <button
            key={tab}
            type="button"
            onClick={() => setSection(tab)}
            style={{
              padding: "8px 14px",
              borderRadius: 8,
              border: "1px solid #2b2e39",
              background: section === tab ? DEFAULT_WHITE_LABEL_CONFIG.primaryAccentHex : "#191b24",
              color: "#f0f0f6",
              cursor: "pointer",
              fontSize: 13,
            }}
          >
            {tab}
          </button>
        ))}
      </nav>

      <section style={{ marginTop: 24, padding: 20, borderRadius: 12, background: "#191b24", border: "1px solid #2b2e39" }}>
        <h2 style={{ marginTop: 0, fontSize: 16 }}>Active Module: {section}</h2>
        <p style={{ color: "#9698af", fontSize: 14, lineHeight: 1.5 }}>
          Unified clean-room studio shell decoupled from legacy Hatch Brand Studio and configured via white-label contracts.
        </p>
        <div style={{ fontSize: 12, fontFamily: "monospace", background: "#101116", padding: 12, borderRadius: 8 }}>
          Safe Zones Loaded: {Object.keys(PLATFORM_SAFE_ZONES).join(", ")} | Scene Fixture:{" "}
          {validatedScene.id} ({validatedScene.layers.length} layers) | Brand Contrast Ratio:{" "}
          {primaryContrast}:1
        </div>
      </section>
    </main>
  );
}
