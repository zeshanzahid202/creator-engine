import React, { useEffect, useState } from "react";
import { Icon } from "@iconify/react";
import { Copy, Download, ExternalLink, Lock, PlayCircle, Search, ShieldCheck, Upload } from "lucide-react";
import type { CreatorEngineClient } from "@creator-engine/sdk";

const OFFLINE_LUCIDE_SAMPLE = [
  "lucide:sparkles", "lucide:play", "lucide:film", "lucide:camera", "lucide:mic",
  "lucide:scissors", "lucide:music", "lucide:zap", "lucide:flame", "lucide:star",
  "lucide:heart", "lucide:bookmark", "lucide:download", "lucide:share-2", "lucide:layers",
  "lucide:palette", "lucide:type", "lucide:subtitles", "lucide:aperture", "lucide:wand-2",
  "lucide:trending-up", "lucide:award", "lucide:clock", "lucide:check-circle-2",
];

const BUILTIN_LOTTIE = [
  {
    id: "atelier-pulse",
    title: "Atelier Pulse Ring",
    license: "Original (MIT)",
    data: {
      v: "5.7.4", fr: 30, ip: 0, op: 60, w: 200, h: 200, nm: "AtelierPulse", ddd: 0, assets: [],
      layers: [
        {
          ddd: 0, ind: 1, ty: 4, nm: "Ring", sr: 1,
          ks: {
            o: { a: 1, k: [{ t: 0, s: [100] }, { t: 45, s: [0] }, { t: 60, s: [0] }] },
            r: { a: 0, k: 0 }, p: { a: 0, k: [100, 100, 0] }, a: { a: 0, k: [0, 0, 0] },
            s: { a: 1, k: [{ t: 0, s: [25, 25, 100] }, { t: 45, s: [120, 120, 100] }, { t: 60, s: [120, 120, 100] }] },
          },
          shapes: [
            { ty: "el", s: { a: 0, k: [120, 120] }, p: { a: 0, k: [0, 0] }, nm: "Circle" },
            { ty: "st", c: { a: 0, k: [0.0, 0.78, 0.91, 1] }, o: { a: 0, k: 100 }, w: { a: 0, k: 8 }, nm: "Stroke" },
          ],
          ip: 0, op: 60, st: 0,
        },
        {
          ddd: 0, ind: 2, ty: 4, nm: "Core", sr: 1,
          ks: {
            o: { a: 0, k: 100 }, r: { a: 0, k: 0 }, p: { a: 0, k: [100, 100, 0] }, a: { a: 0, k: [0, 0, 0] },
            s: { a: 1, k: [{ t: 0, s: [85, 85, 100] }, { t: 30, s: [108, 108, 100] }, { t: 60, s: [85, 85, 100] }] },
          },
          shapes: [
            { ty: "el", s: { a: 0, k: [48, 48] }, p: { a: 0, k: [0, 0] }, nm: "CoreDot" },
            { ty: "fl", c: { a: 0, k: [0.0, 0.34, 1.0, 1] }, o: { a: 0, k: 100 }, nm: "Fill" },
          ],
          ip: 0, op: 60, st: 0,
        },
      ],
    },
  },
];

export function ExternalDiscoveryView({
  client,
  workspaceId,
  projectId,
  onImported,
  onUseInDesign,
  onUseInVideo,
  onUseInAudio,
  onNotify,
}: {
  client: CreatorEngineClient;
  workspaceId: string;
  projectId: string;
  onImported: () => Promise<void>;
  onUseInDesign?: (assetId: string) => void;
  onUseInVideo?: (assetId: string) => void;
  onUseInAudio?: (assetId: string) => void;
  onNotify: (msg: string, isError?: boolean) => void;
}): React.ReactElement {
  const [query, setQuery] = useState("cinema");
  const [assetType, setAssetType] = useState("all");
  const [source, setSource] = useState("all");
  const [commercialOnly, setCommercialOnly] = useState(true);
  const [offlineMode, setOfflineMode] = useState(false);
  const [results, setResults] = useState<Array<Record<string, unknown>>>([]);
  const [sourceStatus, setSourceStatus] = useState<Record<string, { status: string; count: number; message: string; cached?: boolean }>>({});
  const [loading, setLoading] = useState(false);
  const [importingId, setImportingId] = useState<string | null>(null);

  const runSearch = async () => {
    setLoading(true);
    try {
      const res = await client.searchExternalAssets({
        q: query,
        asset_type: assetType,
        source,
        commercial_only: commercialOnly,
        page_size: 12,
        workspace_id: workspaceId,
      });
      setResults(res.data.results || []);
      setSourceStatus(res.data.source_status || {});
      setOfflineMode(Boolean(res.data.offline_mode));
    } catch (err) {
      onNotify(`External search failed: ${(err as Error).message}`, true);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void runSearch();
  }, []);

  const handleImport = async (item: Record<string, unknown>, dest: "library" | "design" | "video" | "audio" = "library") => {
    setImportingId(String(item.id));
    try {
      const res = await client.importExternalAsset(workspaceId, item, projectId || undefined);
      await onImported();
      if (dest === "design" && onUseInDesign) onUseInDesign(res.data.id);
      else if (dest === "video" && onUseInVideo) onUseInVideo(res.data.id);
      else if (dest === "audio" && onUseInAudio) onUseInAudio(res.data.id);
      else onNotify(`Imported "${res.data.file_name}" (${res.data.license || "licensed"}) into workspace.`);
    } catch (err) {
      onNotify(`Import failed: ${(err as Error).message}`, true);
    } finally {
      setImportingId(null);
    }
  };

  return (
    <div style={{ display: "grid", gap: 14 }}>
      <div className="ce-card" style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center" }}>
        <div style={{ position: "relative", flex: "1 1 220px" }}>
          <input
            className="ce-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter") void runSearch(); }}
            placeholder="Search Openverse, Unsplash, Pixabay, Iconify..."
            style={{ paddingLeft: 30 }}
          />
          <Search size={13} style={{ position: "absolute", left: 10, top: 10, color: "var(--ce-muted)" }} />
        </div>
        <select className="ce-select" value={assetType} onChange={(e) => setAssetType(e.target.value)}>
          <option value="all">All Types</option>
          <option value="image">Images</option>
          <option value="audio">Audio</option>
          <option value="video">Video</option>
          <option value="icon">Icons</option>
        </select>
        <select className="ce-select" value={source} onChange={(e) => setSource(e.target.value)}>
          <option value="all">All Sources</option>
          <option value="openverse">Openverse (Free)</option>
          <option value="iconify">Iconify</option>
          <option value="unsplash">Unsplash (Key + Attribution)</option>
          <option value="pixabay">Pixabay (Key + 24h Cache)</option>
          <option value="pexels" disabled>Pexels (Disabled)</option>
        </select>
        <label style={{ display: "flex", alignItems: "center", gap: 5, fontSize: 12 }}>
          <input type="checkbox" checked={commercialOnly} onChange={(e) => setCommercialOnly(e.target.checked)} />
          Commercial Only
        </label>
        <button type="button" className="ce-btn ce-btn-primary" disabled={loading} onClick={() => void runSearch()}>
          {loading ? "Searching..." : "Search"}
        </button>
      </div>

      <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
        {Object.entries(sourceStatus).map(([sid, st]) => (
          <span key={sid} className={st.status === "ok" ? "ce-badge ce-badge-ok" : st.status === "disabled" ? "ce-badge ce-badge-err" : "ce-badge"} title={st.message}>
            {st.status === "disabled" && <Lock size={10} />}
            {sid.toUpperCase()}: {st.status === "ok" ? `${st.count}${st.cached ? " (cached)" : ""}` : st.status}
          </span>
        ))}
      </div>

      {offlineMode && (
        <div className="ce-banner-err">
          Offline Mode is active in Workspace Settings — external network lookups are paused to preserve offline determinism. Disable Offline Mode in Settings to search remote APIs.
        </div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(250px, 1fr))", gap: 12 }}>
        {results.map((item) => {
          const id = String(item.id);
          const type = String(item.asset_type);
          return (
            <div key={id} className="ce-card" style={{ padding: 12, display: "grid", gap: 8 }}>
              <div style={{ height: 118, borderRadius: 6, overflow: "hidden", background: "var(--ce-bg)", display: "grid", placeItems: "center", border: "1px solid var(--ce-border)" }}>
                {type === "image" && item.preview_url ? (
                  <img src={String(item.preview_url)} alt={String(item.title)} style={{ width: "100%", height: "100%", objectFit: "cover" }} loading="lazy" />
                ) : type === "audio" && item.download_url ? (
                  <audio controls src={String(item.download_url)} style={{ width: "92%" }} preload="none" />
                ) : type === "icon" ? (
                  <Icon icon={String((item.metadata as Record<string, unknown>)?.icon_name || item.title)} width={42} />
                ) : (
                  <PlayCircle size={28} />
                )}
              </div>
              <div>
                <div style={{ fontSize: 12, fontWeight: 600, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{String(item.title)}</div>
                <div className="ce-mono" style={{ fontSize: 10, color: "var(--ce-muted)", marginTop: 2 }}>
                  {String(item.source_label)} · {String(item.license)}
                </div>
                {Boolean(item.attribution_text) && (
                  <div style={{ fontSize: 10, color: "var(--ce-muted)", marginTop: 3 }}>
                    <ShieldCheck size={10} style={{ verticalAlign: "middle" }} /> {String(item.attribution_text).slice(0, 75)}
                  </div>
                )}
              </div>
              <div style={{ display: "flex", gap: 6, justifyContent: "space-between", flexWrap: "wrap" }}>
                {Boolean(item.source_url) && (
                  <a className="ce-btn" style={{ padding: "4px 8px", fontSize: 11 }} href={String(item.source_url)} target="_blank" rel="noreferrer">
                    <ExternalLink size={11} /> Source
                  </a>
                )}
                {type === "image" && onUseInDesign && (
                  <button
                    type="button"
                    className="ce-btn ce-btn-primary"
                    style={{ padding: "4px 8px", fontSize: 11 }}
                    disabled={importingId === id}
                    onClick={() => void handleImport(item, "design")}
                  >
                    <Download size={11} /> {importingId === id ? "Importing..." : "Use in Design"}
                  </button>
                )}
                <button
                  type="button"
                  className={type === "image" && onUseInDesign ? "ce-btn" : "ce-btn ce-btn-primary"}
                  style={{ padding: "4px 8px", fontSize: 11 }}
                  disabled={importingId === id}
                  onClick={() => void handleImport(item, "library")}
                >
                  <Download size={11} /> {importingId === id ? "Importing..." : "Import"}
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function IconifyBrowserView({ onNotify }: { onNotify: (msg: string, isError?: boolean) => void }): React.ReactElement {
  const [filter, setFilter] = useState("");
  const [size, setSize] = useState(28);
  const [color, setColor] = useState("#FF4A1F");
  const [iconifyReady, setIconifyReady] = useState<{ IconComp: React.ComponentType<{ icon: string; width?: number; color?: string }> } | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.all([import("@iconify/react"), import("@iconify-json/lucide/icons.json")])
      .then(([mod, iconsMod]) => {
        if (cancelled) return;
        const iconData = (iconsMod as { default?: unknown }).default ?? iconsMod;
        mod.addCollection(iconData as Parameters<typeof mod.addCollection>[0]);
        setIconifyReady({ IconComp: mod.Icon });
      })
      .catch(() => {
        if (!cancelled) onNotify("Failed to load offline Lucide icon collection.", true);
      });
    return () => {
      cancelled = true;
    };
  }, [onNotify]);

  const visible = OFFLINE_LUCIDE_SAMPLE.filter((n) => !filter.trim() || n.toLowerCase().includes(filter.toLowerCase()));

  return (
    <div style={{ display: "grid", gap: 12 }}>
      <div className="ce-card" style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "center" }}>
        <input className="ce-input" style={{ flex: "1 1 200px" }} placeholder="Filter bundled offline Lucide icons..." value={filter} onChange={(e) => setFilter(e.target.value)} />
        <label className="ce-mono" style={{ fontSize: 11, display: "flex", gap: 6, alignItems: "center" }}>
          {size}px <input type="range" min={18} max={56} value={size} onChange={(e) => setSize(Number(e.target.value))} />
        </label>
        <input type="color" value={color} onChange={(e) => setColor(e.target.value)} aria-label="Icon Color" />
        <span className="ce-badge ce-badge-ok">Offline ISC / MIT</span>
      </div>
      {!iconifyReady ? (
        <div className="ce-card" style={{ fontSize: 12, color: "var(--ce-muted)" }}>
          Loading offline Lucide vector icon pack on demand...
        </div>
      ) : (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(115px, 1fr))", gap: 10 }}>
          {visible.map((name) => {
            const IconComp = iconifyReady.IconComp;
            return (
              <button
                key={name}
                type="button"
                className="ce-card"
                style={{ padding: 12, display: "grid", placeItems: "center", gap: 6, cursor: "pointer" }}
                onClick={() => {
                  void navigator.clipboard?.writeText(`<Icon icon="${name}" width={${size}} color="${color}" />`);
                  onNotify(`Copied Iconify snippet for ${name}`);
                }}
                title="Click to copy editable React snippet"
              >
                <IconComp icon={name} width={size} color={color} />
                <span className="ce-mono" style={{ fontSize: 9, color: "var(--ce-muted)" }}>
                  {name.replace("lucide:", "")} <Copy size={9} style={{ verticalAlign: "middle" }} />
                </span>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}

export function DotLottieBrowserView({ onNotify }: { onNotify: (msg: string, isError?: boolean) => void }): React.ReactElement {
  const [speed, setSpeed] = useState(1);
  const [customUrl, setCustomUrl] = useState<string | null>(null);
  const [customName, setCustomName] = useState<string>("");
  const [DotLottieComp, setDotLottieComp] = useState<React.ComponentType<Record<string, unknown>> | null>(null);

  useEffect(() => {
    let cancelled = false;
    import("@lottiefiles/dotlottie-react")
      .then((mod) => {
        if (!cancelled) setDotLottieComp(() => mod.DotLottieReact as unknown as React.ComponentType<Record<string, unknown>>);
      })
      .catch(() => {
        if (!cancelled) onNotify("Failed to initialize dotLottie WASM player.", true);
      });
    return () => {
      cancelled = true;
    };
  }, [onNotify]);

  useEffect(() => {
    return () => {
      if (customUrl) URL.revokeObjectURL(customUrl);
    };
  }, [customUrl]);

  const handleLocalFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const { validateLottieFileClient } = await import("../utils/security");
      await validateLottieFileClient(file);
      if (customUrl) URL.revokeObjectURL(customUrl);
      setCustomUrl(URL.createObjectURL(file));
      setCustomName(file.name);
      onNotify(`Loaded local animation "${file.name}" into dotLottie player.`);
    } catch (err) {
      onNotify(`Rejected unsafe/invalid animation "${file.name}": ${(err as Error).message}`, true);
    }
  };

  return (
    <div style={{ display: "grid", gap: 12 }}>
      <div className="ce-card" style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 10 }}>
        <div>
          <strong>dotLottie Motion Player</strong>
          <div style={{ fontSize: 11, color: "var(--ce-muted)" }}>Powered by @lottiefiles/dotlottie-react (MIT). Preview built-in or validated local .lottie / .json files.</div>
        </div>
        <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
          <label className="ce-mono" style={{ fontSize: 11, display: "flex", gap: 6, alignItems: "center" }}>
            Speed {speed}x <input type="range" min={0.5} max={2.5} step={0.25} value={speed} onChange={(e) => setSpeed(Number(e.target.value))} />
          </label>
          <label className="ce-btn ce-btn-primary" style={{ cursor: "pointer" }}>
            <Upload size={13} /> Import .lottie / .json
            <input type="file" accept=".lottie,.json" onChange={(e) => void handleLocalFile(e)} style={{ display: "none" }} />
          </label>
        </div>
      </div>

      {!DotLottieComp ? (
        <div className="ce-card" style={{ fontSize: 12, color: "var(--ce-muted)" }}>
          Loading dotLottie WASM player on demand...
        </div>
      ) : (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))", gap: 12 }}>
          {BUILTIN_LOTTIE.map((preset) => (
            <div key={preset.id} className="ce-card" style={{ padding: 14, display: "grid", gap: 8 }}>
              <div style={{ height: 180, background: "var(--ce-bg)", borderRadius: 6, border: "1px solid var(--ce-border)", display: "grid", placeItems: "center" }}>
                <DotLottieComp data={preset.data} loop autoplay speed={speed} style={{ width: 150, height: 150 }} />
              </div>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <strong style={{ fontSize: 12 }}>{preset.title}</strong>
                <span className="ce-badge ce-badge-ok" style={{ fontSize: 9 }}>{preset.license}</span>
              </div>
            </div>
          ))}
          {customUrl && (
            <div className="ce-card" style={{ padding: 14, display: "grid", gap: 8 }}>
              <div style={{ height: 180, background: "var(--ce-bg)", borderRadius: 6, border: "1px solid var(--ce-border)", display: "grid", placeItems: "center" }}>
                <DotLottieComp src={customUrl} loop autoplay speed={speed} style={{ width: 150, height: 150 }} />
              </div>
              <strong style={{ fontSize: 12 }}>{customName}</strong>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
