import React, { useMemo, useState } from "react";
import { Download, Heart, Loader2, Search, ShieldCheck, Sparkles, Type } from "lucide-react";
import {
  AtelierVariation,
  BrandArtworkTypography,
  BrandEditorialArtwork,
  BrandKey,
  CREATIVE_RESOURCES,
  ResourceCategory,
  SHOWCASE_BRANDS,
} from "./atelier2Data";
import { WEIGHT_LABELS } from "../typography/fontConstants";
import type { FontCatalogEntry, InstalledFontEntry } from "../typography/fontTypes";

const CATEGORIES: ResourceCategory[] = [
  "All",
  "Photography",
  "Footage",
  "Vectors & Textures",
  "Music & SFX",
  "Fonts",
  "Filters & LUTs",
  "Transitions & Motion",
];

export function AtelierResourceDiscovery({
  variation,
  onSelectBrandForStudio,
  onOpenTypography,
  onNotify,
}: {
  variation: AtelierVariation;
  onSelectBrandForStudio: (brandKey: BrandKey, target: "design" | "video") => void;
  onOpenTypography?: () => void;
  onNotify: (msg: string) => void;
}): React.ReactElement {
  const [query, setQuery] = useState("");
  const [cat, setCat] = useState<ResourceCategory>("All");
  const [favoritesOnly, setFavoritesOnly] = useState(false);
  const [favs, setFavs] = useState<Record<string, boolean>>({ res_01: true, res_07: true });

  const filtered = CREATIVE_RESOURCES.filter((item) => {
    if (cat !== "All" && item.category !== cat) return false;
    if (favoritesOnly && !favs[item.id]) return false;
    if (query.trim()) {
      const q = query.trim().toLowerCase();
      return `${item.title} ${item.category} ${item.collection} ${item.spec}`.toLowerCase().includes(q);
    }
    return true;
  });

  const gridCols = variation === "precision" ? "repeat(4, 1fr)" : variation === "expression" ? "repeat(3, 1fr)" : "repeat(3, 1fr)";

  return (
    <div style={{ display: "grid", gap: variation === "precision" ? 10 : 18 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
        <div>
          <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>
            CURATED CLEAN-ROOM RESOURCE ECOSYSTEM · CC0 / LICENSE VERIFIED
          </div>
          <h2 className={variation === "editorial" ? "at2-serif" : ""} style={{ margin: "4px 0 0", fontSize: variation === "precision" ? 18 : 26 }}>
            Stock Photography, Footage, Stems, Fonts &amp; LUTs
          </h2>
        </div>

        <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
          <div style={{ position: "relative" }}>
            <Search size={13} style={{ position: "absolute", left: 10, top: 10, opacity: 0.6 }} />
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search photography, LUTs, SFX..."
              style={{
                padding: "7px 10px 7px 30px",
                background: "var(--a-card)",
                color: "var(--a-ink)",
                border: "1px solid var(--a-line)",
                borderRadius: 3,
                fontSize: 12,
                width: 220,
              }}
            />
          </div>
          <button
            type="button"
            className={favoritesOnly ? "at2-btn at2-btn-primary" : "at2-btn"}
            onClick={() => setFavoritesOnly((v) => !v)}
          >
            <Heart size={12} /> Favorites ({Object.values(favs).filter(Boolean).length})
          </button>
        </div>
      </div>

      <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
        {CATEGORIES.map((c) => (
          <button
            key={c}
            type="button"
            className={cat === c ? "at2-btn at2-btn-primary" : "at2-btn"}
            style={{ padding: variation === "precision" ? "4px 9px" : "6px 12px", fontSize: 11 }}
            onClick={() => setCat(c)}
          >
            {c}
          </button>
        ))}
        {onOpenTypography && (
          <button
            type="button"
            className="at2-btn"
            style={{ padding: variation === "precision" ? "4px 9px" : "6px 12px", fontSize: 11, borderColor: "var(--a-blue)", color: "var(--a-blue-tint)" }}
            onClick={onOpenTypography}
          >
            <Type size={12} /> Google Fonts Offline Library →
          </button>
        )}
      </div>

      {cat === "Fonts" && onOpenTypography && (
        <div
          style={{
            padding: "12px 16px",
            background: "var(--a-blue-soft)",
            border: "1px solid var(--a-blue)",
            borderRadius: 4,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: 10,
            fontSize: 12.5,
          }}
        >
          <span>
            <strong>Curated Google Fonts Offline Vault:</strong> 65 verified serif, sans-serif, display, handwriting, variable &amp; multilingual families — downloaded on demand with preserved licenses.
          </span>
          <button type="button" className="at2-btn at2-btn-primary" onClick={onOpenTypography}>
            <Type size={12} /> Open Typography Library
          </button>
        </div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: gridCols, gap: variation === "precision" ? 10 : 16 }}>
        {filtered.map((item) => {
          const b = SHOWCASE_BRANDS.find((x) => x.key === item.previewBrand) || SHOWCASE_BRANDS[0];
          const isFav = Boolean(favs[item.id]);
          return (
            <div key={item.id} className="at2-gallery-card" style={{ padding: variation === "precision" ? 10 : 14, display: "grid", gap: 10 }}>
              <BrandEditorialArtwork brand={b} aspect={variation === "expression" ? "4:5" : "16:9"} compact />
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "start", gap: 6 }}>
                <div>
                  <span className="at2-mono" style={{ fontSize: 9.5, color: "var(--a-blue-tint)" }}>{item.category} · {item.collection}</span>
                  <div style={{ fontWeight: 700, fontSize: 13.5, marginTop: 2 }}>{item.title}</div>
                  <div style={{ fontSize: 11, color: "var(--a-muted)", marginTop: 2 }}>{item.spec} · {item.license}</div>
                </div>
                <button
                  type="button"
                  aria-label={`Favorite ${item.title}`}
                  className="at2-btn"
                  style={{ padding: "4px 7px", color: isFav ? "var(--a-blue)" : "var(--a-muted)" }}
                  onClick={() => setFavs((p) => ({ ...p, [item.id]: !p[item.id] }))}
                >
                  <Heart size={12} fill={isFav ? "currentColor" : "none"} />
                </button>
              </div>
              <button
                type="button"
                className="at2-btn"
                onClick={() => {
                  const dest = item.category === "Footage" || item.category === "Music & SFX" || item.category === "Transitions & Motion" ? "video" : "design";
                  onNotify(`Loaded "${item.title}" into ${dest === "video" ? "Video Timeline" : "Design Studio"} asset bin.`);
                  onSelectBrandForStudio(b.key, dest);
                }}
              >
                <Sparkles size={11} /> Use in Studio
              </button>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function AtelierTemplateGallery({
  variation,
  onApplyTemplate,
}: {
  variation: AtelierVariation;
  onApplyTemplate: (brandKey: BrandKey, target: "design" | "factory") => void;
}): React.ReactElement {
  const [sectorFilter, setSectorFilter] = useState<string>("All");
  const sectors = ["All", "Luxury & Beauty", "Architecture & Interior", "Consumer Technology", "Fashion & Lifestyle", "Organic Products", "Travel & Cinematic Media"];

  const visible = SHOWCASE_BRANDS.filter((b) => sectorFilter === "All" || b.sector === sectorFilter);

  return (
    <div style={{ display: "grid", gap: variation === "precision" ? 12 : 18 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "end", flexWrap: "wrap", gap: 10 }}>
        <div>
          <div className="at2-mono" style={{ fontSize: 10.5, color: "var(--a-blue-tint)" }}>
            EDITABLE SCENEGRAPH v1.0 CAMPAIGN FAMILIES · BOUND TO $DNA TOKENS
          </div>
          <h2 className={variation === "editorial" ? "at2-serif" : ""} style={{ margin: "4px 0 0", fontSize: variation === "precision" ? 19 : 26 }}>
            Curated Multi-Format Template Families (6 Flagship Houses)
          </h2>
        </div>
      </div>

      <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
        {sectors.map((s) => (
          <button
            key={s}
            type="button"
            className={sectorFilter === s ? "at2-btn at2-btn-primary" : "at2-btn"}
            style={{ padding: "5px 10px", fontSize: 11 }}
            onClick={() => setSectorFilter(s)}
          >
            {s}
          </button>
        ))}
      </div>

      <div style={{ display: "grid", gridTemplateColumns: variation === "precision" ? "repeat(3, 1fr)" : "repeat(2, 1fr)", gap: 16 }}>
        {visible.map((b) => (
          <div key={b.key} className="at2-gallery-card" style={{ padding: variation === "precision" ? 12 : 18, display: "grid", gap: 12 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div>
                <span className="at2-mono" style={{ fontSize: 10, color: "var(--a-blue-tint)" }}>{b.sector.toUpperCase()}</span>
                <div className={variation === "editorial" ? "at2-serif" : ""} style={{ fontSize: 18, fontWeight: 700 }}>{b.name} — {b.campaignTitle}</div>
              </div>
              <span className="at2-pill">4 Formats</span>
            </div>

            <BrandEditorialArtwork brand={b} aspect={variation === "expression" ? "16:9" : "1:1"} compact />

            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
              <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
                {b.formats.map((f) => (
                  <span key={f.id} className="at2-mono" style={{ fontSize: 10, padding: "2px 6px", background: "var(--a-surface)", border: "1px solid var(--a-line)" }}>
                    {f.aspect} ({f.size})
                  </span>
                ))}
              </div>
              <div style={{ display: "flex", gap: 6 }}>
                <button type="button" className="at2-btn" onClick={() => onApplyTemplate(b.key, "design")}>Open Canvas</button>
                <button type="button" className="at2-btn at2-btn-primary" onClick={() => onApplyTemplate(b.key, "factory")}>Generate Family</button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export interface AtelierActiveFontState extends BrandArtworkTypography {
  slug?: string;
}

export function AtelierCanvasTypographyControls({
  catalogFonts,
  installedFonts,
  favorites,
  downloadingSet,
  activeFont,
  onChangeActiveFont,
  onQuickDownload,
  onOpenLibrary,
}: {
  catalogFonts: FontCatalogEntry[];
  installedFonts: Record<string, InstalledFontEntry>;
  favorites: string[];
  downloadingSet: Set<string>;
  activeFont: AtelierActiveFontState;
  onChangeActiveFont: (next: AtelierActiveFontState) => void;
  onQuickDownload: (font: FontCatalogEntry) => Promise<InstalledFontEntry | null>;
  onOpenLibrary: () => void;
}): React.ReactElement {
  const sortedFonts = useMemo(() => {
    return [...catalogFonts].sort((a, b) => {
      const aInst = installedFonts[a.slug] ? 2 : 0;
      const bInst = installedFonts[b.slug] ? 2 : 0;
      const aFav = favorites.includes(a.slug) ? 1 : 0;
      const bFav = favorites.includes(b.slug) ? 1 : 0;
      if (aInst + aFav !== bInst + bFav) return bInst + bFav - (aInst + aFav);
      return a.family.localeCompare(b.family);
    });
  }, [catalogFonts, installedFonts, favorites]);

  const currentMeta = catalogFonts.find((f) => f.slug === activeFont.slug);
  const isCurrentInstalled = currentMeta ? Boolean(installedFonts[currentMeta.slug]) : false;
  const isDl = currentMeta ? downloadingSet.has(currentMeta.slug) : false;

  const handleSelectFamily = async (slug: string) => {
    if (!slug) {
      onChangeActiveFont({ ...activeFont, slug: undefined, family: undefined });
      return;
    }
    const font = catalogFonts.find((f) => f.slug === slug);
    if (!font) return;
    if (!installedFonts[font.slug]) {
      const saved = await onQuickDownload(font);
      if (!saved) return;
    }
    const weight = font.weights.includes(activeFont.weight || 700)
      ? activeFont.weight || 700
      : font.weights.includes(700)
      ? 700
      : font.weights[0] || 400;
    onChangeActiveFont({
      slug: font.slug,
      family: font.family,
      weight,
      italic: font.hasItalic ? Boolean(activeFont.italic) : false,
      letterSpacing: activeFont.letterSpacing ?? 0,
      direction: font.isRtl ? "rtl" : "ltr",
    });
  };

  return (
    <div style={{ display: "grid", gap: 8, paddingTop: 10, borderTop: "1px solid var(--a-line)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
        <span className="at2-mono" style={{ fontSize: 10, color: "var(--a-blue-tint)" }}>
          <Type size={11} style={{ verticalAlign: "middle", marginRight: 4 }} />
          CANVAS TYPOGRAPHY
        </span>
        <button type="button" className="at2-btn" style={{ padding: "3px 7px", fontSize: 10 }} onClick={onOpenLibrary}>
          Library →
        </button>
      </div>

      <select
        value={activeFont.slug || ""}
        onChange={(e) => handleSelectFamily(e.target.value)}
        aria-label="Canvas font family"
        style={{ padding: "6px 8px", background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)", borderRadius: 3, fontSize: 11.5 }}
      >
        <option value="">Brand Default Stack</option>
        {sortedFonts.map((f) => (
          <option key={f.slug} value={f.slug}>
            {installedFonts[f.slug] ? "● " : "○ "}
            {favorites.includes(f.slug) ? "★ " : ""}
            {f.family} ({f.license})
          </option>
        ))}
      </select>

      {currentMeta && (
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, flexWrap: "wrap", fontSize: 10.5, color: "var(--a-muted)" }}>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 4 }}>
            <ShieldCheck size={11} /> {currentMeta.license} · {currentMeta.licenseFile}
          </span>
          {isCurrentInstalled ? (
            <span style={{ color: "#10b981", fontWeight: 700 }}>Offline Ready</span>
          ) : (
            <button type="button" className="at2-btn" style={{ padding: "2px 7px", fontSize: 10 }} disabled={isDl} onClick={() => onQuickDownload(currentMeta)}>
              {isDl ? <Loader2 size={10} /> : <Download size={10} />} Cache
            </button>
          )}
        </div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: "1fr auto auto", gap: 5 }}>
        <select
          value={activeFont.weight || 700}
          onChange={(e) => onChangeActiveFont({ ...activeFont, weight: Number(e.target.value) })}
          aria-label="Font weight"
          style={{ padding: "5px 6px", background: "var(--a-card)", color: "var(--a-ink)", border: "1px solid var(--a-line)", borderRadius: 3, fontSize: 11 }}
        >
          {(currentMeta?.weights || [400, 500, 600, 700, 800]).map((w) => (
            <option key={w} value={w}>
              {w} {WEIGHT_LABELS[w] || ""}
            </option>
          ))}
        </select>
        <button
          type="button"
          className={activeFont.italic ? "at2-btn at2-btn-primary" : "at2-btn"}
          style={{ padding: "4px 9px", fontSize: 11, fontStyle: "italic" }}
          onClick={() => onChangeActiveFont({ ...activeFont, italic: !activeFont.italic })}
          title="Italic"
        >
          I
        </button>
        <button
          type="button"
          className={activeFont.direction === "rtl" ? "at2-btn at2-btn-primary" : "at2-btn"}
          style={{ padding: "4px 7px", fontSize: 10.5 }}
          onClick={() => onChangeActiveFont({ ...activeFont, direction: activeFont.direction === "rtl" ? "ltr" : "rtl" })}
          title="Toggle RTL / LTR"
        >
          {activeFont.direction === "rtl" ? "RTL" : "LTR"}
        </button>
      </div>

      <label className="at2-mono" style={{ fontSize: 10, color: "var(--a-muted)", display: "grid", gap: 2 }}>
        <span>TRACKING: {(activeFont.letterSpacing ?? 0).toFixed(1)}px</span>
        <input
          type="range"
          min={-3}
          max={10}
          step={0.5}
          value={activeFont.letterSpacing ?? 0}
          onChange={(e) => onChangeActiveFont({ ...activeFont, letterSpacing: Number(e.target.value) })}
        />
      </label>
    </div>
  );
}
