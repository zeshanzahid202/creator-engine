import React, { useMemo, useState } from "react";
import { CreatorEngineClient } from "@creator-engine/sdk";
import "./atelier2.css";
import { AtelierEditorial } from "./AtelierEditorial";
import { AtelierExpression } from "./AtelierExpression";
import { AtelierPrecision } from "./AtelierPrecision";
import {
  ATELIER_SCREEN_ITEMS,
  AtelierScreen,
  AtelierVariation,
  BrandKey,
} from "./atelier2Data";
import type { AtelierActiveFontState } from "./AtelierSharedPanels";
import { useTypographyLibrary } from "../typography/useTypographyLibrary";
import type { CanvasTypographyApplyOptions, FontCatalogEntry } from "../typography/fontTypes";

const API_BASE =
  (typeof window !== "undefined" ? new URLSearchParams(window.location.search).get("apiBase") : null) ||
  (typeof import.meta !== "undefined" && import.meta.env && import.meta.env.VITE_API_URL) ||
  "http://127.0.0.1:8000/api/v1";

export function Atelier2Shell(): React.ReactElement {
  const params = new URLSearchParams(window.location.search);
  const protoParam = (params.get("prototypes") || "atelier-editorial").toLowerCase();
  const initialVar: AtelierVariation =
    protoParam.includes("precision") ? "precision" : protoParam.includes("expression") ? "expression" : "editorial";
  const initialScreen = (params.get("screen") as AtelierScreen) || "website";

  const [variation, setVariation] = useState<AtelierVariation>(initialVar);
  const [screen, setScreen] = useState<AtelierScreen>(
    ATELIER_SCREEN_ITEMS.some((x) => x.id === initialScreen) ? initialScreen : "website"
  );
  const [mode, setMode] = useState<"light" | "dark">("light");
  const [activeBrandKey, setActiveBrandKey] = useState<BrandKey>("maison");
  const [activeFont, setActiveFont] = useState<AtelierActiveFontState>({ weight: 700, direction: "ltr" });
  const [shellToast, setShellToast] = useState("");

  const sdkClient = useMemo(() => {
    const token = typeof localStorage !== "undefined" ? localStorage.getItem("ce_studio_access_token") || undefined : undefined;
    return new CreatorEngineClient({ baseUrl: API_BASE, accessToken: token });
  }, []);

  const notify = (msg: string) => {
    setShellToast(msg);
    setTimeout(() => setShellToast((prev) => (prev === msg ? "" : prev)), 3200);
  };

  const typography = useTypographyLibrary({ client: sdkClient, onNotify: notify });

  const handleApplyFontToCanvas = async (font: FontCatalogEntry, opts?: CanvasTypographyApplyOptions) => {
    if (!typography.installedFonts[font.slug]) {
      const saved = await typography.quickDownload(font);
      if (!saved) return;
    }
    setActiveFont({
      slug: font.slug,
      family: font.family,
      weight: opts?.weight ?? (font.weights.includes(700) ? 700 : font.weights[0] || 400),
      italic: Boolean(opts?.italic && font.hasItalic),
      letterSpacing: opts?.letterSpacing ?? 0,
      direction: opts?.direction ?? (font.isRtl ? "rtl" : "ltr"),
    });
    setScreen("design");
    notify(`Applied ${font.family} (${font.license}) to ATELIER canvas.`);
  };

  const sharedProps = {
    screen,
    onSelectScreen: setScreen,
    mode,
    onToggleMode: () => setMode((m) => (m === "light" ? "dark" : "light")),
    activeBrandKey,
    onSelectBrand: setActiveBrandKey,
    typography,
    activeFont,
    onChangeActiveFont: setActiveFont,
    onApplyFontToCanvas: handleApplyFontToCanvas,
    shellToast,
    onNotify: notify,
  };

  return (
    <div>
      {/* ATELIER 2.0 Variation Checkpoint Switcher */}
      <div className="at2-switcher">
        <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap" }}>
          <span style={{ fontWeight: 700, letterSpacing: "0.04em", marginRight: 6, color: "#93c5fd" }}>
            ATELIER 2.0:
          </span>
          {(
            [
              { id: "editorial", label: "1. ATELIER — Editorial" },
              { id: "precision", label: "2. ATELIER — Precision" },
              { id: "expression", label: "3. ATELIER — Expression" },
            ] as const
          ).map((v) => (
            <button
              key={v.id}
              type="button"
              className={`at2-var-btn ${variation === v.id ? "is-active" : ""}`}
              onClick={() => setVariation(v.id)}
            >
              {v.label}
            </button>
          ))}
        </div>

        <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
          {ATELIER_SCREEN_ITEMS.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`at2-view-btn ${screen === item.id ? "is-active" : ""}`}
              onClick={() => setScreen(item.id)}
            >
              {item.label}
            </button>
          ))}
        </div>

        <button
          type="button"
          className="at2-var-btn"
          onClick={() => setMode((m) => (m === "light" ? "dark" : "light"))}
        >
          Theme: {mode === "light" ? "Light" : "Dark"}
        </button>
      </div>

      {variation === "editorial" && <AtelierEditorial {...sharedProps} />}
      {variation === "precision" && <AtelierPrecision {...sharedProps} />}
      {variation === "expression" && <AtelierExpression {...sharedProps} />}
    </div>
  );
}
