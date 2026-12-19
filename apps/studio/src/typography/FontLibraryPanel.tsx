import React, { useEffect, useMemo, useState } from "react";
import {
  Archive,
  Check,
  CheckCircle2,
  Copy,
  Download,
  ExternalLink,
  FileText,
  Globe,
  HardDrive,
  Heart,
  Loader2,
  Paintbrush,
  RotateCcw,
  Search,
  ShieldCheck,
  SlidersHorizontal,
  Trash2,
  WifiOff,
  X,
} from "lucide-react";
import "./typography.css";
import {
  AXIS_LABELS,
  CATEGORY_FILTERS,
  SAMPLE_PRESETS,
  WEIGHT_LABELS,
  buildVariationCss,
  formatBytes,
  getLicenseMeta,
} from "./fontConstants";
import {
  exportOfflineFontPackZip,
  generateFontFaceCss,
  triggerBlobDownload,
} from "./fontLoader";
import type {
  CanvasTypographyApplyOptions,
  FontCatalogEntry,
  FontFileSpec,
  InstalledFontEntry,
  LicensePayload,
} from "./fontTypes";

interface FontLibraryPanelProps {
  compact?: boolean;
  heading?: string;
  catalogFonts: FontCatalogEntry[];
  installedFonts: Record<string, InstalledFontEntry>;
  favorites: string[];
  diskBytes: number;
  backendOnline: boolean;
  downloadingSet: Set<string>;
  livePreviewEnabled: boolean;
  onSetLivePreviewEnabled: (val: boolean) => void;
  onToggleFavorite: (slug: string) => void;
  onQuickDownload: (font: FontCatalogEntry) => Promise<InstalledFontEntry | null>;
  onDownloadFiles: (font: FontCatalogEntry, files: FontFileSpec[]) => Promise<InstalledFontEntry | null>;
  onDownloadAllFavorites: () => Promise<void>;
  onRemoveFont: (slug: string, filename?: string) => Promise<void>;
  onFetchLicense: (font: Pick<FontCatalogEntry, "slug" | "licenseDir" | "licenseFile" | "license">) => Promise<LicensePayload>;
  onLookupFromGitHub: (query: string) => Promise<FontCatalogEntry | null>;
  onResolveFileUrl: (entry: InstalledFontEntry, file: FontFileSpec) => string;
  onBuildManifestMarkdown: () => string;
  onApplyToCanvas?: (font: FontCatalogEntry, opts?: CanvasTypographyApplyOptions) => void | Promise<void>;
  onNotify?: (msg: string, isError?: boolean) => void;
}

export function FontLibraryPanel({
  compact = false,
  heading = "Offline Google Fonts Library",
  catalogFonts,
  installedFonts,
  favorites,
  diskBytes,
  backendOnline,
  downloadingSet,
  livePreviewEnabled,
  onSetLivePreviewEnabled,
  onToggleFavorite,
  onQuickDownload,
  onDownloadFiles,
  onDownloadAllFavorites,
  onRemoveFont,
  onFetchLicense,
  onLookupFromGitHub,
  onResolveFileUrl,
  onBuildManifestMarkdown,
  onApplyToCanvas,
  onNotify,
}: FontLibraryPanelProps): React.ReactElement {
  const [subTab, setSubTab] = useState<"browse" | "vault">("browse");
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("all");
  const [scriptFilter, setScriptFilter] = useState("all");
  const [licenseFilter, setLicenseFilter] = useState("all");
  const [sortBy, setSortBy] = useState("curated");
  const [previewText, setPreviewText] = useState("");
  const [previewSize, setPreviewSize] = useState(compact ? 22 : 26);

  const [lookupQuery, setLookupQuery] = useState("");
  const [lookingUp, setLookingUp] = useState(false);

  const [inspectorFont, setInspectorFont] = useState<FontCatalogEntry | null>(null);
  const [licenseFont, setLicenseFont] = useState<FontCatalogEntry | null>(null);
  const [exportingZip, setExportingZip] = useState(false);

  const installedList = useMemo(
    () => Object.values(installedFonts).sort((a, b) => (b.downloadedAt || "").localeCompare(a.downloadedAt || "")),
    [installedFonts]
  );

  const allScripts = useMemo(() => {
    const map = new Map<string, string>();
    for (const f of catalogFonts) {
      (f.subsets || []).forEach((s, i) => {
        if (!map.has(s)) map.set(s, f.subsetLabels?.[i] || s);
      });
    }
    return [...map.entries()].sort((a, b) => a[1].localeCompare(b[1]));
  }, [catalogFonts]);

  const counts = useMemo<Record<string, number>>(() => {
    return {
      all: catalogFonts.length,
      serif: catalogFonts.filter((f) => f.category === "serif").length,
      "sans-serif": catalogFonts.filter((f) => f.category === "sans-serif").length,
      display: catalogFonts.filter((f) => f.category === "display").length,
      handwriting: catalogFonts.filter((f) => f.category === "handwriting").length,
      monospace: catalogFonts.filter((f) => f.category === "monospace").length,
      variable: catalogFonts.filter((f) => f.isVariable).length,
      multilingual: catalogFonts.filter((f) => f.isMultilingual).length,
      favorites: favorites.filter((s) => catalogFonts.some((f) => f.slug === s)).length,
      installed: installedList.length,
    };
  }, [catalogFonts, favorites, installedList.length]);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    let list = catalogFonts.filter((f) => {
      if (category === "variable" && !f.isVariable) return false;
      if (category === "multilingual" && !f.isMultilingual) return false;
      if (category === "favorites" && !favorites.includes(f.slug)) return false;
      if (category === "installed" && !installedFonts[f.slug]) return false;
      if (["serif", "sans-serif", "display", "handwriting", "monospace"].includes(category) && f.category !== category) {
        return false;
      }
      if (scriptFilter !== "all" && !(f.subsets || []).includes(scriptFilter)) return false;
      if (licenseFilter !== "all" && f.license !== licenseFilter) return false;
      if (q) {
        const hay = [
          f.family,
          f.slug,
          f.category,
          f.license,
          ...(f.designers || []),
          ...(f.tags || []),
          ...(f.subsets || []),
          ...(f.subsetLabels || []),
        ]
          .join(" ")
          .toLowerCase();
        return hay.includes(q);
      }
      return true;
    });

    if (sortBy === "name") {
      list = [...list].sort((a, b) => a.family.localeCompare(b.family));
    } else if (sortBy === "weights") {
      list = [...list].sort((a, b) => (b.weights?.length || 0) - (a.weights?.length || 0));
    } else if (sortBy === "installed") {
      list = [...list].sort((a, b) =>
        (installedFonts[b.slug]?.downloadedAt || "").localeCompare(installedFonts[a.slug]?.downloadedAt || "")
      );
    } else {
      list = [...list].sort((a, b) => {
        const sa = (installedFonts[a.slug] ? 2 : 0) + (favorites.includes(a.slug) ? 1 : 0);
        const sb = (installedFonts[b.slug] ? 2 : 0) + (favorites.includes(b.slug) ? 1 : 0);
        if (sa !== sb) return sb - sa;
        return a.family.localeCompare(b.family);
      });
    }
    return list;
  }, [catalogFonts, search, category, scriptFilter, licenseFilter, sortBy, favorites, installedFonts]);

  const handleLookup = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!lookupQuery.trim()) return;
    setLookingUp(true);
    try {
      const found = await onLookupFromGitHub(lookupQuery);
      if (found) {
        setInspectorFont(found);
        onNotify?.(`Imported ${found.family} metadata from google/fonts (${found.license}).`);
        setLookupQuery("");
      }
    } catch (err) {
      onNotify?.((err as Error).message, true);
    } finally {
      setLookingUp(false);
    }
  };

  const handleExportZip = async () => {
    if (!installedList.length) return;
    setExportingZip(true);
    try {
      const md = onBuildManifestMarkdown();
      const blob = await exportOfflineFontPackZip(installedList, onResolveFileUrl, md);
      triggerBlobDownload(blob, `creator-engine-fonts-${installedList.length}.zip`);
      onNotify?.(`Exported ${installedList.length} offline font families + preserved licenses (.zip).`);
    } catch (err) {
      onNotify?.((err as Error).message, true);
    } finally {
      setExportingZip(false);
    }
  };

  const handleExportManifestMd = () => {
    const md = onBuildManifestMarkdown();
    triggerBlobDownload(new Blob([md], { type: "text/markdown;charset=utf-8" }), "FONT-LICENSES-SUMMARY.md");
    onNotify?.("Exported FONT-LICENSES-SUMMARY.md.");
  };

  const handleExportFavoritesJson = () => {
    const payload = {
      exportedAt: new Date().toISOString(),
      sourceRepo: "https://github.com/google/fonts",
      favorites: favorites.map((slug) => {
        const f = catalogFonts.find((x) => x.slug === slug);
        return f ? { slug, family: f.family, license: f.license, repoUrl: f.repoUrl } : { slug };
      }),
    };
    triggerBlobDownload(new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" }), "creator-engine-font-favorites.json");
    onNotify?.("Exported font favorites JSON.");
  };

  const missingFavCount = favorites.filter((s) => !installedFonts[s]).length;

  return (
    <div className="ce-typo-root">
      {/* Header Strip */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", flexWrap: "wrap", gap: 12 }}>
        <div>
          <div style={{ fontSize: 10.5, fontFamily: "Consolas, monospace", color: "var(--t-accent-tint)", letterSpacing: "0.06em" }}>
            OFFICIAL GITHUB.COM/GOOGLE/FONTS · ON-DEMAND · LICENSES PRESERVED
          </div>
          <h2 className="at2-serif" style={{ margin: "3px 0 0", fontSize: compact ? 19 : 25 }}>
            {heading}
          </h2>
        </div>

        <div style={{ display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }}>
          <span className={`ce-typo-badge ${installedList.length ? "ok" : ""}`}>
            <HardDrive size={11} /> {installedList.length} offline · {formatBytes(diskBytes)}
          </span>
          <span className={`ce-typo-badge ${backendOnline ? "ok" : "cobalt"}`}>
            {backendOnline ? "API Disk + IndexedDB" : "Browser IndexedDB"}
          </span>
          <button
            type="button"
            className={`ce-typo-btn ${subTab === "browse" ? "ce-typo-btn-primary" : ""}`}
            onClick={() => setSubTab("browse")}
          >
            Library ({catalogFonts.length})
          </button>
          <button
            type="button"
            className={`ce-typo-btn ${subTab === "vault" ? "ce-typo-btn-primary" : ""}`}
            onClick={() => setSubTab("vault")}
          >
            Offline &amp; Licenses ({installedList.length})
          </button>
        </div>
      </div>

      {subTab === "browse" ? (
        <>
          <div className="ce-typo-banner">
            <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              {livePreviewEnabled ? <Globe size={14} color="var(--t-accent-tint)" /> : <WifiOff size={14} />}
              <span>
                <strong>{livePreviewEnabled ? "Live previews enabled:" : "Strict offline mode:"}</strong>{" "}
                {livePreviewEnabled
                  ? "Uncached cards stream lightweight previews; clicking Download saves binaries + licenses offline."
                  : "Zero fonts are bundled (~154 KB metadata only). Only families you download render offline."}
              </span>
            </div>
            <button
              type="button"
              className={`ce-typo-btn ${livePreviewEnabled ? "ce-typo-btn-primary" : ""}`}
              onClick={() => onSetLivePreviewEnabled(!livePreviewEnabled)}
            >
              {livePreviewEnabled ? "Switch to Strict Offline" : "Enable Live Previews"}
            </button>
          </div>

          <div className="ce-typo-controls">
            <div className="ce-typo-row">
              <div className="ce-typo-search">
                <Search size={13} />
                <input
                  className="ce-typo-input"
                  type="search"
                  placeholder="Search family, designer, script (Arabic, Urdu, Japanese), tag, license..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>

              <select className="ce-typo-select" value={scriptFilter} onChange={(e) => setScriptFilter(e.target.value)} aria-label="Filter by script">
                <option value="all">All scripts</option>
                {allScripts.map(([slug, label]) => (
                  <option key={slug} value={slug}>
                    {label}
                  </option>
                ))}
              </select>

              <select className="ce-typo-select" value={licenseFilter} onChange={(e) => setLicenseFilter(e.target.value)} aria-label="Filter by license">
                <option value="all">All licenses</option>
                <option value="OFL">SIL OFL 1.1</option>
                <option value="APACHE2">Apache 2.0</option>
                <option value="UFL">Ubuntu FL 1.0</option>
              </select>

              <select className="ce-typo-select" value={sortBy} onChange={(e) => setSortBy(e.target.value)} aria-label="Sort fonts">
                <option value="curated">Sort: Curated</option>
                <option value="name">Sort: A–Z</option>
                <option value="weights">Sort: Most Weights</option>
                <option value="installed">Sort: Recently Cached</option>
              </select>

              <form onSubmit={handleLookup} style={{ display: "flex", gap: 6, flex: "0 1 260px" }}>
                <input
                  className="ce-typo-input"
                  style={{ flex: 1, minWidth: 140 }}
                  placeholder="Fetch any google/fonts family..."
                  value={lookupQuery}
                  onChange={(e) => setLookupQuery(e.target.value)}
                />
                <button type="submit" className="ce-typo-btn" disabled={lookingUp || !lookupQuery.trim()}>
                  {lookingUp ? <Loader2 size={13} className="ce-typo-spin" /> : <Download size={13} />}
                  Fetch
                </button>
              </form>
            </div>

            <div className="ce-typo-preview-bar">
              <input
                className="ce-typo-input"
                style={{ flex: "1 1 240px" }}
                placeholder="Type custom specimen preview text across all cards..."
                value={previewText}
                onChange={(e) => setPreviewText(e.target.value)}
              />
              <select
                className="ce-typo-select"
                value=""
                onChange={(e) => {
                  const found = SAMPLE_PRESETS.find((p) => p.id === e.target.value);
                  if (found) setPreviewText(found.text);
                }}
              >
                <option value="">Sample script...</option>
                {SAMPLE_PRESETS.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.label}
                  </option>
                ))}
              </select>
              <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: 11.5, color: "var(--t-muted)" }}>
                Size
                <input type="range" min={16} max={48} value={previewSize} onChange={(e) => setPreviewSize(Number(e.target.value))} style={{ width: 90 }} />
                <span style={{ fontFamily: "Consolas, monospace", minWidth: 32 }}>{previewSize}px</span>
              </label>
              {previewText && (
                <button type="button" className="ce-typo-btn" onClick={() => setPreviewText("")}>
                  Reset
                </button>
              )}
            </div>

            <div className="ce-typo-pills">
              {CATEGORY_FILTERS.map((cat) => (
                <button
                  key={cat.id}
                  type="button"
                  className={`ce-typo-pill ${category === cat.id ? "active" : ""}`}
                  onClick={() => setCategory(cat.id)}
                >
                  {cat.id === "favorites" && <Heart size={11} />}
                  {cat.label}
                  <span style={{ opacity: 0.72 }}>{counts[cat.id] ?? 0}</span>
                </button>
              ))}
            </div>
          </div>

          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, fontSize: 12, color: "var(--t-muted)" }}>
            <span>
              Showing <strong style={{ color: "var(--t-ink)" }}>{filtered.length}</strong> of {catalogFonts.length} curated families
            </span>
            {category === "favorites" && missingFavCount > 0 && (
              <button type="button" className="ce-typo-btn ce-typo-btn-primary" onClick={onDownloadAllFavorites}>
                <Download size={12} /> Download All Favorites ({missingFavCount})
              </button>
            )}
          </div>

          {filtered.length === 0 ? (
            <div style={{ padding: 36, textAlign: "center", border: "1px dashed var(--t-line)", borderRadius: 4, color: "var(--t-muted)", fontSize: 13 }}>
              No matching families. Clear filters or fetch any family directly from <code style={{ color: "var(--t-ink)" }}>google/fonts</code> above.
            </div>
          ) : (
            <div className={`ce-typo-grid ${compact ? "compact" : ""}`}>
              {filtered.map((font) => {
                const inst = installedFonts[font.slug];
                const isInstalled = Boolean(inst?.files?.length);
                const isFav = favorites.includes(font.slug);
                const isDl = downloadingSet.has(font.slug);
                const lic = getLicenseMeta(font.license);
                const canRender = isInstalled || livePreviewEnabled;
                const sample = previewText.trim() || font.sampleText;
                const isRtl = previewText.trim() ? /[\u0600-\u06FF\u0590-\u05FF]/.test(previewText) : font.isRtl;
                const cachedBytes = (inst?.files || []).reduce((s, f) => s + (f.size || 0), 0);

                return (
                  <article key={font.slug} className={`ce-typo-card ${isInstalled ? "installed" : ""}`}>
                    <div style={{ display: "grid", gap: 7 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 8 }}>
                        <button
                          type="button"
                          onClick={() => setInspectorFont(font)}
                          style={{ textAlign: "left", background: "transparent", border: "none", padding: 0, color: "inherit", cursor: "pointer", minWidth: 0 }}
                        >
                          <div style={{ fontWeight: 700, fontSize: 14.5, display: "flex", alignItems: "center", gap: 6 }}>
                            <span>{font.family}</span>
                            {isInstalled && <CheckCircle2 size={13} color="var(--t-ok)" />}
                          </div>
                          <div style={{ fontSize: 11, color: "var(--t-muted)" }}>
                            {(font.designers || []).slice(0, 2).join(", ") || "Unknown"}
                          </div>
                        </button>
                        <button
                          type="button"
                          aria-label={`Favorite ${font.family}`}
                          className="ce-typo-btn"
                          style={{ padding: "4px 6px", color: isFav ? "var(--t-accent-tint)" : "var(--t-muted)" }}
                          onClick={() => onToggleFavorite(font.slug)}
                        >
                          <Heart size={12} fill={isFav ? "currentColor" : "none"} />
                        </button>
                      </div>

                      <div style={{ display: "flex", flexWrap: "wrap", gap: 4 }}>
                        <span className="ce-typo-badge">{font.category}</span>
                        {font.isVariable && <span className="ce-typo-badge cobalt">VF · {font.axes.length} axis</span>}
                        {font.isMultilingual && <span className="ce-typo-badge">Multi</span>}
                        {font.isRtl && <span className="ce-typo-badge">RTL</span>}
                        <button
                          type="button"
                          className={`ce-typo-badge ${lic.tone}`}
                          style={{ cursor: "pointer" }}
                          onClick={() => setLicenseFont(font)}
                        >
                          <ShieldCheck size={10} /> {font.license}
                        </button>
                      </div>
                    </div>

                    <div
                      className={`ce-typo-specimen ${canRender ? "loaded" : ""}`}
                      onClick={() => setInspectorFont(font)}
                    >
                      <div
                        style={{
                          fontFamily: canRender
                            ? `"${font.family}", ${font.category === "serif" ? "Georgia, serif" : font.category === "monospace" ? "monospace" : "sans-serif"}`
                            : font.category === "serif"
                            ? "Georgia, serif"
                            : font.category === "monospace"
                            ? "Consolas, monospace"
                            : "inherit",
                          fontSize: `${previewSize}px`,
                          lineHeight: 1.25,
                          direction: isRtl ? "rtl" : "ltr",
                          textAlign: isRtl ? "right" : "left",
                          wordBreak: "break-word",
                          opacity: canRender ? 1 : 0.72,
                        }}
                      >
                        {sample}
                      </div>
                      <div style={{ marginTop: 8, display: "flex", justifyContent: "space-between", fontSize: 10.5, color: "var(--t-muted)" }}>
                        <span>
                          {font.weights.length} wt{font.weights.length === 1 ? "" : "s"}
                          {font.hasItalic ? " + italic" : ""}
                        </span>
                        <span style={{ color: isInstalled ? "var(--t-ok)" : livePreviewEnabled ? "var(--t-accent-tint)" : "var(--t-muted)" }}>
                          {isInstalled ? `Offline · ${formatBytes(cachedBytes)}` : livePreviewEnabled ? "Streaming" : "Not cached"}
                        </span>
                      </div>
                    </div>

                    <div style={{ display: "flex", justifyContent: "space-between", gap: 6, flexWrap: "wrap" }}>
                      <button type="button" className="ce-typo-btn" onClick={() => setInspectorFont(font)}>
                        <SlidersHorizontal size={12} /> Inspect
                      </button>
                      <div style={{ display: "flex", gap: 5 }}>
                        {onApplyToCanvas && (
                          <button type="button" className="ce-typo-btn" onClick={() => onApplyToCanvas(font)}>
                            <Paintbrush size={12} /> Apply
                          </button>
                        )}
                        {isInstalled ? (
                          <button type="button" className="ce-typo-btn ce-typo-btn-ok" onClick={() => setInspectorFont(font)}>
                            <CheckCircle2 size={12} /> Ready
                          </button>
                        ) : (
                          <button
                            type="button"
                            className="ce-typo-btn ce-typo-btn-primary"
                            disabled={isDl}
                            onClick={() => onQuickDownload(font)}
                          >
                            {isDl ? <Loader2 size={12} className="ce-typo-spin" /> : <Download size={12} />}
                            {isDl ? "Saving..." : "Download"}
                          </button>
                        )}
                      </div>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </>
      ) : (
        /* Offline Cache & License Vault */
        <div style={{ display: "grid", gap: 14 }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, justifyContent: "space-between", alignItems: "center" }}>
            <div style={{ fontSize: 12.5, color: "var(--t-muted)" }}>
              {installedList.length} families cached · {formatBytes(diskBytes)} total (vs ~1.5+ GB full google/fonts repo)
            </div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
              {missingFavCount > 0 && (
                <button type="button" className="ce-typo-btn" onClick={onDownloadAllFavorites}>
                  <Heart size={12} /> Download Favorites ({missingFavCount})
                </button>
              )}
              <button type="button" className="ce-typo-btn" disabled={!favorites.length} onClick={handleExportFavoritesJson}>
                <Download size={12} /> Favorites JSON
              </button>
              <button type="button" className="ce-typo-btn" disabled={!installedList.length} onClick={handleExportManifestMd}>
                <FileText size={12} /> License Report (.md)
              </button>
              <button type="button" className="ce-typo-btn ce-typo-btn-primary" disabled={!installedList.length || exportingZip} onClick={handleExportZip}>
                {exportingZip ? <Loader2 size={12} className="ce-typo-spin" /> : <Archive size={12} />}
                Export Offline Pack (.zip)
              </button>
            </div>
          </div>

          {installedList.length === 0 ? (
            <div style={{ padding: 36, textAlign: "center", border: "1px dashed var(--t-line)", borderRadius: 4, color: "var(--t-muted)", fontSize: 13 }}>
              No fonts downloaded offline yet. Download only the families and weights you need from the Library tab.
            </div>
          ) : (
            <div style={{ background: "var(--t-card)", border: "1px solid var(--t-line)", borderRadius: 4, overflow: "hidden" }}>
              <div className="ce-typo-vault-row head" style={{ background: "var(--t-surface)", fontSize: 10.5, fontWeight: 700, textTransform: "uppercase", color: "var(--t-muted)" }}>
                <div>Family</div>
                <div>License</div>
                <div>Files</div>
                <div>Size</div>
                <div style={{ textAlign: "right" }}>Actions</div>
              </div>
              {installedList.map((entry) => {
                const lic = getLicenseMeta(entry.license);
                const size = (entry.files || []).reduce((s, f) => s + (f.size || 0), 0) + (entry.licenseSize || 0);
                const catFont = catalogFonts.find((f) => f.slug === entry.slug) || (entry as unknown as FontCatalogEntry);
                return (
                  <div key={entry.slug} className="ce-typo-vault-row">
                    <div>
                      <button
                        type="button"
                        onClick={() => setInspectorFont(catFont)}
                        style={{ background: "transparent", border: "none", padding: 0, color: "inherit", fontWeight: 700, fontSize: 14, cursor: "pointer", fontFamily: `"${entry.family}", sans-serif` }}
                      >
                        {entry.family}
                      </button>
                      <div style={{ fontSize: 10.5, color: "var(--t-muted)", fontFamily: "Consolas, monospace" }}>
                        {entry.licenseDir}/{entry.slug} · {entry.sourceMode === "backend" ? "Disk+IDB" : "IDB"}
                      </div>
                    </div>
                    <div>
                      <button type="button" className={`ce-typo-badge ${lic.tone}`} style={{ cursor: "pointer" }} onClick={() => setLicenseFont(catFont)}>
                        <ShieldCheck size={10} /> {entry.license} · {entry.licenseFile}
                      </button>
                    </div>
                    <div style={{ color: "var(--t-muted)" }}>{entry.files.length} binary + lic</div>
                    <div style={{ fontFamily: "Consolas, monospace" }}>{formatBytes(size)}</div>
                    <div style={{ display: "flex", justifyContent: "flex-end", gap: 5 }}>
                      {onApplyToCanvas && (
                        <button type="button" className="ce-typo-btn" onClick={() => onApplyToCanvas(catFont)} title="Apply to canvas">
                          <Paintbrush size={12} />
                        </button>
                      )}
                      <button type="button" className="ce-typo-btn" onClick={() => setLicenseFont(catFont)} title="Inspect license">
                        <ShieldCheck size={12} />
                      </button>
                      <button type="button" className="ce-typo-btn ce-typo-btn-danger" onClick={() => onRemoveFont(entry.slug)} title="Remove offline copy">
                        <Trash2 size={12} />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {inspectorFont && (
        <InspectorDrawer
          font={inspectorFont}
          installedEntry={installedFonts[inspectorFont.slug]}
          isFavorite={favorites.includes(inspectorFont.slug)}
          isDownloading={downloadingSet.has(inspectorFont.slug)}
          livePreviewEnabled={livePreviewEnabled}
          onToggleFavorite={() => onToggleFavorite(inspectorFont.slug)}
          onDownloadFiles={onDownloadFiles}
          onRemoveFont={onRemoveFont}
          onOpenLicense={() => setLicenseFont(inspectorFont)}
          onApplyToCanvas={onApplyToCanvas}
          onClose={() => setInspectorFont(null)}
          onNotify={onNotify}
        />
      )}

      {licenseFont && (
        <LicenseViewerModal
          font={licenseFont}
          onFetchLicense={onFetchLicense}
          onClose={() => setLicenseFont(null)}
          onNotify={onNotify}
        />
      )}
    </div>
  );
}

function InspectorDrawer({
  font,
  installedEntry,
  isFavorite,
  isDownloading,
  livePreviewEnabled,
  onToggleFavorite,
  onDownloadFiles,
  onRemoveFont,
  onOpenLicense,
  onApplyToCanvas,
  onClose,
  onNotify,
}: {
  font: FontCatalogEntry;
  installedEntry?: InstalledFontEntry;
  isFavorite: boolean;
  isDownloading: boolean;
  livePreviewEnabled: boolean;
  onToggleFavorite: () => void;
  onDownloadFiles: (font: FontCatalogEntry, files: FontFileSpec[]) => Promise<InstalledFontEntry | null>;
  onRemoveFont: (slug: string, filename?: string) => Promise<void>;
  onOpenLicense: () => void;
  onApplyToCanvas?: (font: FontCatalogEntry, opts?: CanvasTypographyApplyOptions) => void | Promise<void>;
  onClose: () => void;
  onNotify?: (msg: string, isError?: boolean) => void;
}) {
  const isInstalled = Boolean(installedEntry?.files?.length);
  const lic = getLicenseMeta(font.license);
  const [sampleText, setSampleText] = useState(font.sampleText);
  const [size, setSize] = useState(font.category === "display" ? 44 : 32);
  const [weight, setWeight] = useState(font.weights?.includes(400) ? 400 : font.weights?.[0] || 400);
  const [italic, setItalic] = useState(false);
  const [letterSpacing, setLetterSpacing] = useState(0);
  const [rtl, setRtl] = useState(Boolean(font.isRtl));
  const [copiedCss, setCopiedCss] = useState(false);

  const initialAxes = useMemo(() => {
    const m: Record<string, number> = {};
    for (const ax of font.axes || []) m[ax.tag] = ax.default ?? ax.min;
    return m;
  }, [font.axes]);
  const [axisValues, setAxisValues] = useState<Record<string, number>>(initialAxes);

  const [selectedFiles, setSelectedFiles] = useState<Set<string>>(() => {
    const set = new Set<string>();
    if (font.isVariable) {
      (font.files || []).forEach((f) => set.add(f.filename));
    } else {
      const reg = (font.files || []).find((f) => f.weight === 400 && f.style === "normal");
      const bold = (font.files || []).find((f) => f.weight === 700 && f.style === "normal");
      if (reg) set.add(reg.filename);
      if (bold) set.add(bold.filename);
      if (!set.size && font.files?.[0]) set.add(font.files[0].filename);
    }
    return set;
  });

  const installedFileMap = useMemo(() => {
    const m = new Map<string, FontFileSpec>();
    for (const f of installedEntry?.files || []) m.set(f.filename, f);
    return m;
  }, [installedEntry]);

  const cssSnippet = useMemo(
    () => generateFontFaceCss(installedEntry || font, installedEntry ? "local" : "relative"),
    [font, installedEntry]
  );

  const canRender = isInstalled || livePreviewEnabled;

  return (
    <div className="ce-typo-backdrop" onClick={onClose}>
      <aside className="ce-typo-drawer" onClick={(e) => e.stopPropagation()}>
        <div className="ce-typo-pane-head">
          <div style={{ minWidth: 0 }}>
            <div style={{ display: "flex", gap: 6, flexWrap: "wrap", alignItems: "center" }}>
              <h3 className="at2-serif" style={{ margin: 0, fontSize: 21 }}>{font.family}</h3>
              {isInstalled && <span className="ce-typo-badge ok">Offline Ready</span>}
              {font.isVariable && <span className="ce-typo-badge cobalt">Variable</span>}
              <span className={`ce-typo-badge ${lic.tone}`}>{lic.short}</span>
            </div>
            <div style={{ fontSize: 11.5, color: "var(--t-muted)", marginTop: 3 }}>
              {(font.designers || []).join(", ") || "Unknown"} · {font.category} ·{" "}
              <span style={{ fontFamily: "Consolas, monospace" }}>{font.licenseDir}/{font.slug}</span>
            </div>
          </div>
          <div style={{ display: "flex", gap: 5 }}>
            <button type="button" className="ce-typo-btn" onClick={onToggleFavorite}>
              <Heart size={13} fill={isFavorite ? "currentColor" : "none"} />
            </button>
            <button type="button" className="ce-typo-btn" onClick={onClose} aria-label="Close inspector">
              <X size={14} />
            </button>
          </div>
        </div>

        <div className="ce-typo-pane-body">
          <div style={{ display: "grid", gap: 8 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ fontSize: 10.5, fontWeight: 700, textTransform: "uppercase", color: "var(--t-muted)" }}>Interactive Specimen</span>
              <div style={{ display: "flex", gap: 5 }}>
                <button type="button" className={`ce-typo-btn ${rtl ? "ce-typo-btn-primary" : ""}`} onClick={() => setRtl((v) => !v)}>
                  {rtl ? "RTL" : "LTR"}
                </button>
                {font.hasItalic && (
                  <button type="button" className={`ce-typo-btn ${italic ? "ce-typo-btn-primary" : ""}`} style={{ fontStyle: "italic" }} onClick={() => setItalic((v) => !v)}>
                    Italic
                  </button>
                )}
              </div>
            </div>
            <div
              contentEditable
              suppressContentEditableWarning
              onInput={(e) => setSampleText(e.currentTarget.textContent || "")}
              style={{
                padding: 16,
                borderRadius: 4,
                background: "var(--t-surface)",
                border: "1px solid var(--t-line)",
                minHeight: 110,
                fontFamily: canRender ? `"${font.family}", sans-serif` : undefined,
                fontSize: `${size}px`,
                fontWeight: axisValues.wght ?? weight,
                fontStyle: italic ? "italic" : "normal",
                letterSpacing: `${letterSpacing}px`,
                direction: rtl ? "rtl" : "ltr",
                textAlign: rtl ? "right" : "left",
                fontVariationSettings: canRender && font.isVariable ? buildVariationCss(axisValues) : undefined,
                outline: "none",
                wordBreak: "break-word",
              }}
            >
              {sampleText}
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10, fontSize: 11.5 }}>
              <label style={{ display: "grid", gap: 3 }}>
                <span>Size ({size}px)</span>
                <input type="range" min={14} max={84} value={size} onChange={(e) => setSize(Number(e.target.value))} />
              </label>
              <label style={{ display: "grid", gap: 3 }}>
                <span>Tracking ({letterSpacing}px)</span>
                <input type="range" min={-3} max={12} step={0.25} value={letterSpacing} onChange={(e) => setLetterSpacing(Number(e.target.value))} />
              </label>
            </div>
          </div>

          <div style={{ display: "grid", gap: 8 }}>
            <span style={{ fontSize: 10.5, fontWeight: 700, textTransform: "uppercase", color: "var(--t-muted)" }}>
              Weights ({font.weights.length})
            </span>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 5 }}>
              {font.weights.map((w) => (
                <button
                  key={w}
                  type="button"
                  className={`ce-typo-btn ${(axisValues.wght ?? weight) === w ? "ce-typo-btn-primary" : ""}`}
                  onClick={() => {
                    setWeight(w);
                    if (font.axes?.some((a) => a.tag === "wght")) {
                      setAxisValues((p) => ({ ...p, wght: w }));
                    }
                  }}
                >
                  {w} {WEIGHT_LABELS[w] || ""}
                </button>
              ))}
            </div>
          </div>

          {font.axes?.length > 0 && (
            <div style={{ display: "grid", gap: 6 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span style={{ fontSize: 10.5, fontWeight: 700, textTransform: "uppercase", color: "var(--t-muted)" }}>
                  Variable Axes ({font.axes.length})
                </span>
                <button type="button" className="ce-typo-btn" onClick={() => setAxisValues(initialAxes)}>
                  <RotateCcw size={11} /> Reset
                </button>
              </div>
              {font.axes.map((ax) => {
                const info = AXIS_LABELS[ax.tag] || { name: ax.tag, unit: "", step: 1 };
                const val = axisValues[ax.tag] ?? ax.default ?? ax.min;
                return (
                  <div key={ax.tag} className="ce-typo-axis-row">
                    <span>
                      <strong>{info.name}</strong> <span style={{ opacity: 0.6 }}>{ax.tag}</span>
                    </span>
                    <input
                      type="range"
                      min={ax.min}
                      max={ax.max}
                      step={info.step}
                      value={val}
                      onChange={(e) => setAxisValues((p) => ({ ...p, [ax.tag]: Number(e.target.value) }))}
                    />
                    <span style={{ fontFamily: "Consolas, monospace", textAlign: "right" }}>
                      {val}
                      {info.unit}
                    </span>
                  </div>
                );
              })}
            </div>
          )}

          <div style={{ display: "grid", gap: 7 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 6 }}>
              <span style={{ fontSize: 10.5, fontWeight: 700, textTransform: "uppercase", color: "var(--t-muted)" }}>
                On-Demand Files ({font.files.length})
              </span>
              <div style={{ display: "flex", gap: 5 }}>
                <button type="button" className="ce-typo-btn" onClick={() => setSelectedFiles(new Set(font.files.map((f) => f.filename)))}>
                  Select All
                </button>
                <button type="button" className="ce-typo-btn" onClick={onOpenLicense}>
                  <ShieldCheck size={12} /> Inspect {font.licenseFile}
                </button>
              </div>
            </div>
            {(font.files || []).map((f) => {
              const cached = installedFileMap.get(f.filename);
              return (
                <div
                  key={f.filename}
                  style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, padding: "7px 10px", background: "var(--t-surface)", border: "1px solid var(--t-line)", borderRadius: 3, fontSize: 11.5 }}
                >
                  <label style={{ display: "flex", alignItems: "center", gap: 8, cursor: "pointer", minWidth: 0, flex: 1 }}>
                    <input
                      type="checkbox"
                      checked={selectedFiles.has(f.filename)}
                      onChange={() =>
                        setSelectedFiles((prev) => {
                          const next = new Set(prev);
                          if (next.has(f.filename)) next.delete(f.filename);
                          else next.add(f.filename);
                          return next;
                        })
                      }
                    />
                    <div style={{ minWidth: 0 }}>
                      <div style={{ fontFamily: "Consolas, monospace", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                        {f.filename}
                      </div>
                      <div style={{ fontSize: 10.5, color: "var(--t-muted)" }}>
                        {f.isVariable ? "Variable" : `${f.weight} ${WEIGHT_LABELS[f.weight] || ""}`} · {f.style}
                        {cached?.size ? ` · ${formatBytes(cached.size)}` : ""}
                      </div>
                    </div>
                  </label>
                  {cached ? (
                    <button type="button" className="ce-typo-btn ce-typo-btn-danger" style={{ padding: "3px 6px" }} onClick={() => onRemoveFont(font.slug, f.filename)}>
                      <Trash2 size={11} />
                    </button>
                  ) : (
                    <span className="ce-typo-badge">Remote</span>
                  )}
                </div>
              );
            })}
          </div>

          <div style={{ display: "grid", gap: 6 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ fontSize: 10.5, fontWeight: 700, textTransform: "uppercase", color: "var(--t-muted)" }}>Offline @font-face CSS</span>
              <button
                type="button"
                className="ce-typo-btn"
                onClick={async () => {
                  await navigator.clipboard.writeText(cssSnippet);
                  setCopiedCss(true);
                  onNotify?.(`Copied @font-face CSS for ${font.family}`);
                  setTimeout(() => setCopiedCss(false), 1600);
                }}
              >
                {copiedCss ? <Check size={12} /> : <Copy size={12} />} {copiedCss ? "Copied" : "Copy"}
              </button>
            </div>
            <pre className="ce-typo-pre" style={{ maxHeight: 160 }}>{cssSnippet}</pre>
          </div>
        </div>

        <div className="ce-typo-pane-foot">
          <div>
            {isInstalled && (
              <button type="button" className="ce-typo-btn ce-typo-btn-danger" onClick={() => onRemoveFont(font.slug)}>
                <Trash2 size={12} /> Remove Offline
              </button>
            )}
          </div>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            {onApplyToCanvas && (
              <button
                type="button"
                className="ce-typo-btn"
                onClick={() => {
                  onApplyToCanvas(font, {
                    weight: axisValues.wght ?? weight,
                    italic,
                    letterSpacing,
                    direction: rtl ? "rtl" : "ltr",
                    variationSettings: axisValues,
                  });
                  onClose();
                }}
              >
                <Paintbrush size={12} /> Apply to Canvas
              </button>
            )}
            <button
              type="button"
              className="ce-typo-btn ce-typo-btn-primary"
              disabled={isDownloading || selectedFiles.size === 0}
              onClick={() => onDownloadFiles(font, font.files.filter((f) => selectedFiles.has(f.filename)))}
            >
              {isDownloading ? <Loader2 size={12} className="ce-typo-spin" /> : <Download size={12} />}
              Download {selectedFiles.size} + {font.licenseFile}
            </button>
          </div>
        </div>
      </aside>
    </div>
  );
}

function LicenseViewerModal({
  font,
  onFetchLicense,
  onClose,
  onNotify,
}: {
  font: FontCatalogEntry;
  onFetchLicense: (font: Pick<FontCatalogEntry, "slug" | "licenseDir" | "licenseFile" | "license">) => Promise<LicensePayload>;
  onClose: () => void;
  onNotify?: (msg: string, isError?: boolean) => void;
}) {
  const [data, setData] = useState<LicensePayload | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState(false);
  const lic = getLicenseMeta(font.license);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    onFetchLicense(font)
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError((err as Error).message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [font, onFetchLicense]);

  return (
    <div className="ce-typo-backdrop center" onClick={onClose}>
      <div className="ce-typo-modal" onClick={(e) => e.stopPropagation()}>
        <div className="ce-typo-pane-head">
          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <h3 className="at2-serif" style={{ margin: 0, fontSize: 19 }}>{font.family} — License</h3>
              <span className={`ce-typo-badge ${lic.tone}`}>{lic.short}</span>
            </div>
            <div style={{ fontSize: 11.5, color: "var(--t-muted)", marginTop: 2 }}>
              {lic.name} · File: <code>{font.licenseFile}</code> · {data?.localCached ? "Preserved Offline" : "Official Repo"}
            </div>
          </div>
          <button type="button" className="ce-typo-btn" onClick={onClose} aria-label="Close license modal">
            <X size={14} />
          </button>
        </div>

        <div className="ce-typo-pane-body">
          <div style={{ padding: 10, background: "var(--t-surface)", border: "1px solid var(--t-line)", borderRadius: 4, fontSize: 12, color: "var(--t-muted)" }}>
            <strong style={{ color: "var(--t-ink)" }}>Summary:</strong> {lic.summary}
            {font.copyright && <div style={{ marginTop: 4, color: "var(--t-ink)" }}><strong>Copyright:</strong> {font.copyright}</div>}
          </div>
          {loading ? (
            <div style={{ padding: 32, textAlign: "center", color: "var(--t-muted)" }}>
              <Loader2 size={16} className="ce-typo-spin" /> Loading preserved license...
            </div>
          ) : error ? (
            <div style={{ color: "var(--t-danger)", fontSize: 12.5 }}>{error}</div>
          ) : (
            <pre className="ce-typo-pre">{data?.text}</pre>
          )}
        </div>

        <div className="ce-typo-pane-foot">
          <a href={font.repoUrl} target="_blank" rel="noreferrer" style={{ fontSize: 12, display: "inline-flex", alignItems: "center", gap: 4 }}>
            Official google/fonts folder <ExternalLink size={12} />
          </a>
          <div style={{ display: "flex", gap: 6 }}>
            <button
              type="button"
              className="ce-typo-btn"
              disabled={!data?.text}
              onClick={async () => {
                if (!data?.text) return;
                await navigator.clipboard.writeText(data.text);
                setCopied(true);
                onNotify?.(`Copied ${font.licenseFile} for ${font.family}`);
                setTimeout(() => setCopied(false), 1600);
              }}
            >
              {copied ? <Check size={12} /> : <Copy size={12} />} {copied ? "Copied" : "Copy"}
            </button>
            <button
              type="button"
              className="ce-typo-btn ce-typo-btn-primary"
              disabled={!data?.text}
              onClick={() => {
                if (!data?.text) return;
                triggerBlobDownload(new Blob([data.text], { type: "text/plain;charset=utf-8" }), `${font.slug}-${data.licenseFile}`);
              }}
            >
              <Download size={12} /> Download {font.licenseFile}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
