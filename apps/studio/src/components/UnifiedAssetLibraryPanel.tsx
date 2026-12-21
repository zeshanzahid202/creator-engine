import React, { useEffect, useMemo, useState } from "react";
import { Check, Download, Film, Globe, Heart, Image as ImageIcon, Mic, PenTool, Search, Sparkles, Type, Upload } from "lucide-react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import { WorkspaceHeaderBar } from "./WorkspaceFramework";
import { FontLibraryPanel } from "../typography/FontLibraryPanel";
import { useTypographyLibrary } from "../typography/useTypographyLibrary";
import { DotLottieBrowserView, ExternalDiscoveryView, IconifyBrowserView } from "./ExternalDiscoveryPanel";

export type UnifiedAssetCategory =
  | "All"
  | "Photos"
  | "Videos"
  | "Illustrations"
  | "Icons"
  | "Fonts"
  | "Audio"
  | "Sound Effects"
  | "Animations"
  | "Shapes"
  | "Gradients"
  | "Textures"
  | "Backgrounds"
  | "Templates"
  | "User Uploads"
  | "AI-Generated";

const ALL_CATEGORIES: UnifiedAssetCategory[] = [
  "All",
  "Photos",
  "Videos",
  "Illustrations",
  "Icons",
  "Fonts",
  "Audio",
  "Sound Effects",
  "Animations",
  "Shapes",
  "Gradients",
  "Textures",
  "Backgrounds",
  "Templates",
  "User Uploads",
  "AI-Generated",
];

interface UnifiedEntry {
  id: string;
  title: string;
  category: Exclude<UnifiedAssetCategory, "All">;
  sublabel: string;
  license: string;
  actionKind: "stock" | "upload" | "template" | "animation" | "font";
  refId: string;
  previewUrl?: string;
}

export function UnifiedAssetLibraryPanel({
  client,
  workspaceId,
  projectId,
  assets,
  selectedSceneId,
  onRefreshAssets,
  onUseInDesign,
  onUseInVideo,
  onUseInAudio,
  onNotify,
}: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  assets: Array<{ id: string; file_name: string; mime_type: string; file_size_bytes: number; width?: number; height?: number; duration_seconds?: number; status: string }>;
  selectedSceneId?: string;
  onRefreshAssets: () => Promise<void>;
  onUseInDesign: (assetId?: string) => void;
  onUseInVideo: (assetId: string) => void;
  onUseInAudio: (assetId: string) => void;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [sourceScope, setSourceScope] = useState<"unified" | "external" | "vectors" | "motion" | "fonts" | "packs">("unified");
  const [starterPacks, setStarterPacks] = useState<
    Array<{
      pack_id: string;
      name: string;
      description: string;
      license: string;
      installed: boolean;
      verified: boolean;
      disk_bytes: number;
      items: Array<{
        item_id: string;
        title: string;
        kind: string;
        mime_type: string;
        file_name: string;
        duration_seconds?: number;
        license: string;
        file_size_bytes?: number;
        sha256?: string;
      }>;
    }>
  >([]);
  const [category, setCategory] = useState<UnifiedAssetCategory>("All");
  const [query, setQuery] = useState("");
  const [stockItems, setStockItems] = useState<Array<{ id: string; title: string; kind: string; category: string; mime_type: string; file_name: string; license: string }>>([]);
  const [templates, setTemplates] = useState<Array<{ templateId: string; name: string; category: string; description: string }>>([]);
  const [animPresets, setAnimPresets] = useState<Array<{ presetId: string; name: string; durationMs: number }>>([]);

  const typography = useTypographyLibrary({ client, onNotify: (m) => onNotify(m) });

  const [favorites, setFavorites] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem("ce_asset_favorites") || "[]");
    } catch {
      return [];
    }
  });
  const [recentIds, setRecentIds] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem("ce_asset_recent") || "[]");
    } catch {
      return [];
    }
  });
  const [dragOver, setDragOver] = useState(false);
  const [busy, setBusy] = useState(false);
  const [failedPreviews, setFailedPreviews] = useState<Record<string, boolean>>({});
  const [inspectedItem, setInspectedItem] = useState<UnifiedEntry | null>(null);

  useEffect(() => {
    client.listStockMedia("all").then((r) => setStockItems(r.data || [])).catch(() => {});
    client.listSceneTemplates().then((r) => setTemplates(r.data || [])).catch(() => {});
    client.listAnimationPresets().then((r) => setAnimPresets(r.data || [])).catch(() => {});
    client.listStarterPacks().then((r) => setStarterPacks(r.data || [])).catch(() => {});
  }, [workspaceId]);

  const reloadStarterPacks = async () => {
    try {
      const r = await client.listStarterPacks();
      setStarterPacks(r.data || []);
    } catch (e) {
      onNotify((e as Error).message, true);
    }
  };

  const toggleFavorite = (id: string) => {
    setFavorites((prev) => {
      const next = prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id];
      localStorage.setItem("ce_asset_favorites", JSON.stringify(next));
      return next;
    });
  };

  const markRecent = (id: string) => {
    setRecentIds((prev) => {
      const next = [id, ...prev.filter((x) => x !== id)].slice(0, 8);
      localStorage.setItem("ce_asset_recent", JSON.stringify(next));
      return next;
    });
  };

  const entries: UnifiedEntry[] = useMemo(() => {
    const out: UnifiedEntry[] = [];

    for (const st of stockItems) {
      let mappedCat: Exclude<UnifiedAssetCategory, "All"> = "Backgrounds";
      if (st.category === "Textures") mappedCat = "Textures";
      else if (st.category === "Vector Badges" || st.category === "Vector UI") mappedCat = "Shapes";
      else if (st.category === "Vector Frames") mappedCat = "Backgrounds";
      else if (st.category === "Illustrations") mappedCat = "Illustrations";
      else if (st.category === "Icons") mappedCat = "Icons";
      else if (st.category === "Music Stems") mappedCat = "Audio";
      else if (st.category === "SFX") mappedCat = "Sound Effects";
      else if (st.id.includes("cobalt") || st.id.includes("copper")) mappedCat = "Gradients";
      else mappedCat = "Photos";

      out.push({
        id: `stk:${st.id}`,
        title: st.title,
        category: mappedCat,
        sublabel: `${st.file_name} · ${st.mime_type}`,
        license: st.license,
        actionKind: "stock",
        refId: st.id,
        previewUrl: st.kind !== "audio" ? client.getStockPreviewUrl(st.id) : undefined,
      });
    }

    for (const tpl of templates) {
      out.push({
        id: `tpl:${tpl.templateId}`,
        title: tpl.name,
        category: "Templates",
        sublabel: `${tpl.category} · Editable SceneGraph v1.0`,
        license: "Clean-Room UniEraX Template",
        actionKind: "template",
        refId: tpl.templateId,
      });
    }

    for (const anim of animPresets) {
      out.push({
        id: `anim:${anim.presetId}`,
        title: anim.name,
        category: "Animations",
        sublabel: `${anim.durationMs}ms Deterministic Keyframe Track`,
        license: "Clean-Room Motion Preset",
        actionKind: "animation",
        refId: anim.presetId,
      });
    }

    for (const f of typography.catalogFonts.slice(0, 12)) {
      out.push({
        id: `font:${f.slug}`,
        title: f.family,
        category: "Fonts",
        sublabel: `${f.category} · ${typography.installedFonts[f.slug] ? "Cached Offline" : "On-Demand Download"}`,
        license: f.license,
        actionKind: "font",
        refId: f.slug,
      });
    }

    for (const a of assets) {
      const mime = (a.mime_type || "").toLowerCase();
      const lower = a.file_name.toLowerCase();
      let mappedCat: Exclude<UnifiedAssetCategory, "All"> = "User Uploads";
      if (lower.includes("_ai_") || lower.includes("ai_gen")) mappedCat = "AI-Generated";
      else if (mime.startsWith("video/") || /\.(mp4|webm|mov)$/.test(lower)) mappedCat = "Videos";
      else if (mime.startsWith("audio/") || /\.(wav|mp3|ogg)$/.test(lower)) mappedCat = "Audio";
      else if (mime.startsWith("image/") || /\.(png|jpg|jpeg|webp|svg)$/.test(lower)) mappedCat = "Photos";

      out.push({
        id: `up:${a.id}`,
        title: a.file_name,
        category: mappedCat,
        sublabel: `${(a.file_size_bytes / 1024).toFixed(1)} KB · ${a.mime_type}`,
        license: "Workspace Upload (Rights Confirmed)",
        actionKind: "upload",
        refId: a.id,
      });
    }

    return out;
  }, [stockItems, templates, animPresets, assets, typography.catalogFonts, typography.installedFonts]);

  const [debouncedQuery, setDebouncedQuery] = useState(query);
  const [visibleCount, setVisibleCount] = useState<number>(() => {
    try {
      const raw = localStorage.getItem("ce_perf_settings_v1");
      if (raw) {
        const parsed = JSON.parse(raw) as { assetPageSize?: number };
        if (typeof parsed.assetPageSize === "number" && parsed.assetPageSize >= 12) return parsed.assetPageSize;
      }
    } catch {
      // ignore
    }
    return 24;
  });

  useEffect(() => {
    const t = setTimeout(() => setDebouncedQuery(query), 140);
    return () => clearTimeout(t);
  }, [query]);

  const filtered = useMemo(() => {
    const q = debouncedQuery.trim().toLowerCase();
    return entries.filter((item) => {
      if (category !== "All" && category !== "User Uploads" && item.category !== category) return false;
      if (category === "User Uploads" && item.actionKind !== "upload") return false;
      if (q && !item.title.toLowerCase().includes(q) && !item.sublabel.toLowerCase().includes(q) && !item.category.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });
  }, [entries, category, debouncedQuery]);

  const visibleItems = useMemo(() => filtered.slice(0, visibleCount), [filtered, visibleCount]);

  const handleUploadFiles = async (files: FileList | null) => {
    if (!files || files.length === 0 || !workspaceId) return;
    setBusy(true);
    try {
      for (const file of Array.from(files)) {
        const lower = file.name.toLowerCase();
        if (lower.endsWith(".mp4") || lower.endsWith(".webm") || lower.endsWith(".mov")) {
          await client.uploadVideo(workspaceId, file, projectId || undefined);
        } else {
          await client.uploadCreativeAsset(workspaceId, file, projectId || undefined);
        }
      }
      await onRefreshAssets();
      onNotify(`Uploaded ${files.length} file(s) into workspace Asset Library.`);
    } catch (err) {
      onNotify((err as Error).message, true);
    } finally {
      setBusy(false);
    }
  };

  const handleImportStockAndRoute = async (item: UnifiedEntry, destination: "library" | "design" | "video" | "audio") => {
    if (!workspaceId) return;
    markRecent(item.id);
    if (item.actionKind === "upload") {
      if (destination === "design") onUseInDesign(item.refId);
      else if (destination === "video") onUseInVideo(item.refId);
      else if (destination === "audio") onUseInAudio(item.refId);
      return;
    }
    if (item.actionKind === "template") {
      setBusy(true);
      try {
        await client.createScene({
          workspace_id: workspaceId,
          project_id: projectId || undefined,
          title: `${item.title} Copy`,
          template_id: item.refId,
        });
        onNotify(`Created scene from template "${item.title}".`);
        onUseInDesign();
      } catch (err) {
        onNotify((err as Error).message, true);
      } finally {
        setBusy(false);
      }
      return;
    }
    if (item.actionKind === "animation") {
      if (!selectedSceneId) {
        onNotify("Open or create a Design Scene first to apply an animation preset.", true);
        return;
      }
      setBusy(true);
      try {
        await client.applyAnimationPreset(selectedSceneId, item.refId, 2000);
        onNotify(`Applied animation "${item.title}" to active scene.`);
        onUseInDesign();
      } catch (err) {
        onNotify((err as Error).message, true);
      } finally {
        setBusy(false);
      }
      return;
    }
    if (item.actionKind === "stock") {
      setBusy(true);
      try {
        const res = await client.importStockMedia(item.refId, workspaceId, projectId || undefined);
        await onRefreshAssets();
        if (destination === "design" && (res.data.mime_type.startsWith("image/")) && selectedSceneId) {
          await client.insertImageToScene(res.data.id, selectedSceneId);
          onNotify(`Imported "${res.data.file_name}" and placed on Design Canvas.`);
          onUseInDesign(res.data.id);
        } else if (destination === "video") {
          onNotify(`Imported "${res.data.file_name}" into Video Studio.`);
          onUseInVideo(res.data.id);
        } else if (destination === "audio" || res.data.mime_type.startsWith("audio/")) {
          onNotify(`Imported "${res.data.file_name}" into Audio Studio.`);
          onUseInAudio(res.data.id);
        } else {
          onNotify(`Licensed stock asset "${res.data.file_name}" imported to project.`);
        }
      } catch (err) {
        onNotify((err as Error).message, true);
      } finally {
        setBusy(false);
      }
      return;
    }
    setSourceScope("fonts");
  };

  return (
    <div style={{ display: "grid", gap: 16 }}>
      <WorkspaceHeaderBar
        title="Unified Asset Library & Resource Discovery"
        paradigm="10. Asset Library"
        subtitle={`${entries.length} local/stock items + Live External Discovery (Openverse, Unsplash, Pixabay, Iconify) + TypeVault Offline Fonts`}
        extraControls={
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
            <button type="button" className={sourceScope === "unified" ? "ce-btn ce-btn-primary" : "ce-btn"} style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setSourceScope("unified")}>
              Local &amp; Stock
            </button>
            <button type="button" className={sourceScope === "external" ? "ce-btn ce-btn-primary" : "ce-btn"} style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setSourceScope("external")}>
              <Globe size={12} /> External APIs
            </button>
            <button type="button" className={sourceScope === "vectors" ? "ce-btn ce-btn-primary" : "ce-btn"} style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setSourceScope("vectors")}>
              <Sparkles size={12} /> Iconify Vectors
            </button>
            <button type="button" className={sourceScope === "motion" ? "ce-btn ce-btn-primary" : "ce-btn"} style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setSourceScope("motion")}>
              <Film size={12} /> dotLottie Motion
            </button>
            <button type="button" className={sourceScope === "fonts" ? "ce-btn ce-btn-primary" : "ce-btn"} style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setSourceScope("fonts")}>
              <Type size={12} /> TypeVault Fonts
            </button>
            <button type="button" className={sourceScope === "packs" ? "ce-btn ce-btn-primary" : "ce-btn"} style={{ padding: "4px 9px", fontSize: 11 }} onClick={() => setSourceScope("packs")}>
              <Sparkles size={12} /> Starter Packs
            </button>
            <span className="ce-badge ce-badge-ok">
              <Check size={11} /> Provenance Preserved
            </span>
          </div>
        }
      />

      {sourceScope === "packs" ? (
        <div className="ce-card" style={{ display: "grid", gap: 14 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
            <div>
              <h2 className="ce-serif" style={{ margin: 0, fontSize: 18 }}>Optional Content-Addressed Starter Packs ({starterPacks.length})</h2>
              <div className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>
                Original clean-room video fixtures &amp; audio stems with SHA-256 verification and explicit CC0 provenance.
              </div>
            </div>
            <button type="button" className="ce-btn" style={{ fontSize: 11.5 }} onClick={() => void reloadStarterPacks()}>
              Refresh Packs
            </button>
          </div>
          <div style={{ display: "grid", gap: 12 }}>
            {starterPacks.map((pk) => (
              <div key={pk.pack_id} style={{ padding: 14, borderRadius: 10, background: "var(--ce-elevated)", border: "1px solid var(--ce-border)", display: "grid", gap: 10 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8 }}>
                  <div>
                    <strong className="ce-serif" style={{ fontSize: 15 }}>{pk.name}</strong>
                    <div className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>
                      {pk.license} · disk: {(pk.disk_bytes / 1024).toFixed(1)} KB ·{" "}
                      <span className={`ce-badge ${pk.installed ? "ce-badge-ok" : ""}`}>
                        {pk.installed ? (pk.verified ? "Installed & Verified" : "Installed (Unverified)") : "Optional (Not Installed)"}
                      </span>
                    </div>
                    <div style={{ fontSize: 12, color: "var(--ce-muted)", marginTop: 4 }}>{pk.description}</div>
                  </div>
                  <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                    <button
                      type="button"
                      className="ce-btn ce-btn-primary"
                      style={{ padding: "5px 10px", fontSize: 11.5 }}
                      disabled={busy}
                      onClick={async () => {
                        setBusy(true);
                        try {
                          await client.installStarterPack(pk.pack_id);
                          await reloadStarterPacks();
                          onNotify(`Installed & verified starter pack "${pk.name}".`);
                        } catch (e) {
                          onNotify((e as Error).message, true);
                        } finally {
                          setBusy(false);
                        }
                      }}
                    >
                      {pk.installed ? "Reinstall / Verify" : "Install Pack"}
                    </button>
                    {pk.installed && (
                      <>
                        <button
                          type="button"
                          className="ce-btn"
                          style={{ padding: "5px 10px", fontSize: 11.5 }}
                          disabled={busy}
                          onClick={async () => {
                            try {
                              const v = await client.verifyStarterPack(pk.pack_id);
                              onNotify(v.data.verified ? `SHA-256 verified for "${pk.name}".` : `Verification issues: ${v.data.errors.join(", ")}`, !v.data.verified);
                            } catch (e) {
                              onNotify((e as Error).message, true);
                            }
                          }}
                        >
                          Verify Checksums
                        </button>
                        <button
                          type="button"
                          className="ce-btn"
                          style={{ padding: "5px 10px", fontSize: 11.5 }}
                          disabled={busy}
                          onClick={async () => {
                            setBusy(true);
                            try {
                              await client.removeStarterPack(pk.pack_id);
                              await reloadStarterPacks();
                              onNotify(`Removed starter pack "${pk.name}" from disk.`);
                            } catch (e) {
                              onNotify((e as Error).message, true);
                            } finally {
                              setBusy(false);
                            }
                          }}
                        >
                          Remove
                        </button>
                      </>
                    )}
                  </div>
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(240px, 1fr))", gap: 8 }}>
                  {pk.items.map((it) => (
                    <div key={it.item_id} style={{ padding: 10, borderRadius: 8, background: "var(--ce-surface)", border: "1px solid var(--ce-border)", display: "grid", gap: 6 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5 }}>
                        <strong>{it.title}</strong>
                        <span className="ce-badge">{it.kind.toUpperCase()}</span>
                      </div>
                      <div className="ce-mono" style={{ fontSize: 10.5, color: "var(--ce-muted)" }}>
                        {it.file_name} {it.duration_seconds ? `· ${it.duration_seconds}s` : ""} {it.sha256 ? `· sha256:${it.sha256.slice(0, 10)}` : ""}
                      </div>
                      <button
                        type="button"
                        className="ce-btn"
                        style={{ padding: "4px 8px", fontSize: 11, justifySelf: "start" }}
                        disabled={busy}
                        onClick={async () => {
                          setBusy(true);
                          try {
                            await client.importStarterPackItem(pk.pack_id, it.item_id, workspaceId, projectId || undefined);
                            await onRefreshAssets();
                            await reloadStarterPacks();
                            onNotify(`Imported "${it.title}" into Workspace MediaAssets.`);
                          } catch (e) {
                            onNotify((e as Error).message, true);
                          } finally {
                            setBusy(false);
                          }
                        }}
                      >
                        Import to Project
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : sourceScope === "fonts" ? (
        <div className="ce-card">
          <FontLibraryPanel
            heading="TypeVault Offline Font Vault (SIL OFL / Apache 2.0 / UFL)"
            catalogFonts={typography.catalogFonts}
            installedFonts={typography.installedFonts}
            favorites={typography.favorites}
            diskBytes={typography.diskBytes}
            backendOnline={typography.backendOnline}
            downloadingSet={typography.downloadingSet}
            livePreviewEnabled={typography.livePreviewEnabled}
            onSetLivePreviewEnabled={typography.setLivePreviewEnabled}
            onToggleFavorite={typography.toggleFavorite}
            onQuickDownload={typography.quickDownload}
            onDownloadFiles={typography.downloadFontFiles}
            onDownloadAllFavorites={typography.downloadAllFavorites}
            onRemoveFont={typography.removeFont}
            onFetchLicense={typography.fetchLicense}
            onLookupFromGitHub={typography.lookupFromGitHub}
            onResolveFileUrl={typography.resolveFileUrl}
            onBuildManifestMarkdown={typography.buildManifestMarkdown}
            onApplyToCanvas={(font) => {
              onNotify(`Selected font "${font.family}" (${font.license}) — ready in Design Studio.`);
              onUseInDesign();
            }}
            onNotify={(m) => onNotify(m)}
          />
        </div>
      ) : sourceScope === "external" ? (
        <ExternalDiscoveryView
          client={client}
          workspaceId={workspaceId}
          projectId={projectId}
          onImported={onRefreshAssets}
          onUseInDesign={(id) => onUseInDesign(id)}
          onUseInVideo={onUseInVideo}
          onUseInAudio={onUseInAudio}
          onNotify={onNotify}
        />
      ) : sourceScope === "vectors" ? (
        <IconifyBrowserView onNotify={onNotify} />
      ) : sourceScope === "motion" ? (
        <DotLottieBrowserView onNotify={onNotify} />
      ) : (
        <>
          {/* Drag-and-Drop Import Dropzone & Search */}
          <div
            className={`ce-card ${dragOver ? "ce-dropzone-active" : ""}`}
            onDragOver={(e) => {
              e.preventDefault();
              setDragOver(true);
            }}
            onDragLeave={() => setDragOver(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDragOver(false);
              void handleUploadFiles(e.dataTransfer.files);
            }}
            style={{ display: "grid", gap: 12 }}
          >
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
              <div style={{ position: "relative", flex: "1 1 280px" }}>
                <input
                  className="ce-input"
                  placeholder="Search Photos, Videos, Illustrations, Icons, Fonts, Audio, SFX, LUTs, Templates..."
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  style={{ paddingLeft: 34 }}
                />
                <Search size={14} style={{ position: "absolute", left: 10, top: 10, color: "var(--ce-muted)", pointerEvents: "none" }} />
              </div>

              <label className="ce-btn ce-btn-primary" style={{ cursor: "pointer" }}>
                <Upload size={14} /> Import Media (or Drop Files Here)
                <input
                  type="file"
                  multiple
                  accept=".png,.jpg,.jpeg,.webp,.svg,.wav,.mp3,.ogg,.mp4,.webm,.mov"
                  disabled={busy}
                  onChange={(e) => void handleUploadFiles(e.target.files)}
                  style={{ display: "none" }}
                />
              </label>
            </div>

            <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
              {ALL_CATEGORIES.map((cat) => (
                <button
                  key={cat}
                  type="button"
                  className={category === cat ? "ce-btn ce-btn-primary" : "ce-btn"}
                  style={{ padding: "4px 9px", fontSize: 11 }}
                  onClick={() => setCategory(cat)}
                >
                  {cat}
                </button>
              ))}
            </div>
          </div>

          {(favorites.length > 0 || recentIds.length > 0) && (
            <div style={{ display: "flex", gap: 10, flexWrap: "wrap", fontSize: 12, color: "var(--ce-muted)" }}>
              <span className="ce-badge">Favorites: {favorites.length}</span>
              <span className="ce-badge">Recently Used: {recentIds.length}</span>
            </div>
          )}

          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(265px, 1fr))", gap: 14 }}>
            {visibleItems.map((item) => {
              const isFav = favorites.includes(item.id);
              return (
                <div key={item.id} className="ce-card" style={{ padding: 14, display: "grid", gap: 10, alignContent: "space-between" }}>
                  <div style={{ display: "grid", gap: 8 }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6 }}>
                      <span className="ce-badge ce-badge-cobalt" style={{ fontSize: 10 }}>{item.category}</span>
                      <button
                        type="button"
                        className="ce-btn"
                        style={{ padding: "3px 7px", fontSize: 11 }}
                        aria-label={isFav ? "Remove from favorites" : "Add to favorites"}
                        onClick={() => toggleFavorite(item.id)}
                      >
                        <Heart size={12} fill={isFav ? "currentColor" : "none"} />
                      </button>
                    </div>

                    {item.previewUrl && !failedPreviews[item.id] ? (
                      <img
                        src={item.previewUrl}
                        alt={item.title}
                        onError={() => setFailedPreviews((prev) => ({ ...prev, [item.id]: true }))}
                        style={{
                          width: "100%",
                          height: 110,
                          objectFit: item.sublabel.includes("image/svg+xml") ? "contain" : "cover",
                          padding: item.sublabel.includes("image/svg+xml") ? 8 : 0,
                          borderRadius: 6,
                          border: "1px solid var(--ce-border)",
                          background: "var(--ce-elevated)",
                        }}
                      />
                    ) : (
                      <div
                        className="ce-artgrid"
                        style={{
                          height: 76,
                          borderRadius: 6,
                          border: "1px solid var(--ce-border)",
                          backgroundColor: "var(--ce-chrome)",
                          display: "grid",
                          placeItems: "center",
                          color: "var(--ce-accent)",
                        }}
                      >
                        {item.actionKind === "animation" ? <Sparkles size={20} /> : item.actionKind === "font" ? <Type size={20} /> : item.category.includes("Audio") || item.category === "Sound Effects" ? <Mic size={20} /> : <ImageIcon size={20} />}
                      </div>
                    )}

                    <div>
                      <strong style={{ fontSize: 13 }}>{item.title}</strong>
                      <div style={{ fontSize: 11, color: "var(--ce-muted)", marginTop: 2 }}>{item.sublabel}</div>
                      <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)", marginTop: 3 }}>{item.license}</div>
                    </div>
                  </div>

                  <div style={{ display: "flex", gap: 6, flexWrap: "wrap", paddingTop: 6, borderTop: "1px solid var(--ce-border)" }}>
                    {(item.category === "Audio" || item.category === "Sound Effects") ? (
                      <button
                        type="button"
                        className="ce-btn ce-btn-primary"
                        style={{ flex: 1, padding: "5px 8px", fontSize: 11 }}
                        disabled={busy}
                        onClick={() => void handleImportStockAndRoute(item, "audio")}
                      >
                        <Mic size={12} /> Send to Audio
                      </button>
                    ) : item.category === "Videos" ? (
                      <button
                        type="button"
                        className="ce-btn ce-btn-primary"
                        style={{ flex: 1, padding: "5px 8px", fontSize: 11 }}
                        disabled={busy}
                        onClick={() => void handleImportStockAndRoute(item, "video")}
                      >
                        <Film size={12} /> Open in Video
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="ce-btn ce-btn-primary"
                        style={{ flex: 1, padding: "5px 8px", fontSize: 11 }}
                        disabled={busy}
                        onClick={() => void handleImportStockAndRoute(item, "design")}
                      >
                        <PenTool size={12} /> {item.actionKind === "template" ? "Create Scene" : item.actionKind === "font" ? "Inspect Font" : "Send to Design"}
                      </button>
                    )}

                    {item.actionKind === "stock" && (
                      <button
                        type="button"
                        className="ce-btn"
                        style={{ padding: "5px 8px", fontSize: 11 }}
                        disabled={busy}
                        onClick={() => void handleImportStockAndRoute(item, "library")}
                        title="Import license-verified copy into project storage"
                      >
                        <Download size={12} /> Import
                      </button>
                    )}

                    <button
                      type="button"
                      className="ce-btn"
                      style={{ padding: "5px 8px", fontSize: 11 }}
                      onClick={() => setInspectedItem(item)}
                      title="Inspect metadata, provenance, and actions"
                    >
                      Inspect
                    </button>
                  </div>
                </div>
              );
            })}
          </div>

          {inspectedItem && (
            <div className="ce-card" style={{ padding: 14, display: "grid", gap: 10, borderColor: "var(--ce-accent)" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                <strong>Asset Inspector — {inspectedItem.title}</strong>
                <button type="button" className="ce-btn" style={{ padding: "3px 8px", fontSize: 11 }} onClick={() => setInspectedItem(null)}>
                  Close
                </button>
              </div>
              <div className="ce-mono" style={{ fontSize: 11, color: "var(--ce-muted)" }}>
                ID: {inspectedItem.id} · Category: {inspectedItem.category} · {inspectedItem.sublabel}
              </div>
              <div style={{ fontSize: 12 }}>
                <strong>License &amp; Provenance:</strong> {inspectedItem.license}
              </div>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                {inspectedItem.previewUrl && (
                  <a
                    href={inspectedItem.previewUrl}
                    download={inspectedItem.title}
                    className="ce-btn"
                    style={{ fontSize: 11, padding: "4px 10px" }}
                  >
                    <Download size={12} /> Download Preview
                  </a>
                )}
                {inspectedItem.actionKind === "upload" && (
                  <button
                    type="button"
                    className="ce-btn"
                    style={{ fontSize: 11, padding: "4px 10px", borderColor: "var(--ce-danger)", color: "var(--ce-danger)" }}
                    disabled={busy}
                    onClick={async () => {
                      setBusy(true);
                      try {
                        await client.deleteMediaAsset(inspectedItem.refId, false);
                        await onRefreshAssets();
                        setInspectedItem(null);
                        onNotify(`Deleted "${inspectedItem.title}".`);
                      } catch (err) {
                        onNotify((err as Error).message, true);
                      } finally {
                        setBusy(false);
                      }
                    }}
                  >
                    Delete Asset
                  </button>
                )}
              </div>
            </div>
          )}
          {filtered.length > visibleItems.length && (
            <div style={{ display: "flex", justifyContent: "center", paddingTop: 6 }}>
              <button
                type="button"
                className="ce-btn"
                onClick={() => setVisibleCount((c) => c + 24)}
              >
                Show More ({visibleItems.length} of {filtered.length} loaded)
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
