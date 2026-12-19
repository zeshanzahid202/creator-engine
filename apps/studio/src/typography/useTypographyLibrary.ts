import { useCallback, useEffect, useMemo, useState } from "react";
import type { CreatorEngineClient } from "@creator-engine/sdk";
import {
  CURATED_FONT_CATALOG,
  pickDefaultFiles,
} from "./fontConstants";
import {
  cacheFontBinary,
  cacheLicenseText,
  cacheRegistryEntry,
  getAllCachedRegistryEntries,
  getCachedLicenseText,
  removeCachedFamily,
  removeCachedFile,
} from "./fontCache";
import { ensureFontFamilyLoaded, preloadInstalledFonts } from "./fontLoader";
import type {
  FontCatalogEntry,
  FontFileSpec,
  InstalledFontEntry,
  LicensePayload,
} from "./fontTypes";

const LS_FAVS = "ce_font_favorites_v1";
const LS_CUSTOM = "ce_font_custom_v1";
const RAW_BASE = "https://raw.githubusercontent.com/google/fonts/main";

function parseMetadataPbBrowser(metadataText: string, licenseDir: string, slug: string): FontCatalogEntry {
  const str = (block: string, field: string) => {
    const m = block.match(new RegExp(`^\\s*${field}:\\s*"((?:\\\\.|[^"\\\\])*)"`, "m"));
    return m ? m[1].replace(/\\"/g, '"').replace(/\\\\/g, "\\") : null;
  };
  const allStr = (block: string, field: string) => {
    const re = new RegExp(`^\\s*${field}:\\s*"((?:\\\\.|[^"\\\\])*)"`, "gm");
    const out: string[] = [];
    let m: RegExpExecArray | null;
    while ((m = re.exec(block)) !== null) out.push(m[1].replace(/\\"/g, '"').replace(/\\\\/g, "\\"));
    return out;
  };
  const num = (block: string, field: string) => {
    const m = block.match(new RegExp(`^\\s*${field}:\\s*(-?\\d+(?:\\.\\d+)?)`, "m"));
    return m ? Number(m[1]) : null;
  };
  const blocks = (text: string, name: string) => {
    const out: string[] = [];
    const re = new RegExp(`${name}\\s*\\{`, "g");
    let m: RegExpExecArray | null;
    while ((m = re.exec(text)) !== null) {
      let depth = 1;
      let i = m.index + m[0].length;
      const start = i;
      while (i < text.length && depth > 0) {
        if (text[i] === "{") depth++;
        else if (text[i] === "}") depth--;
        i++;
      }
      out.push(text.slice(start, i - 1));
      re.lastIndex = i;
    }
    return out;
  };

  const catMap: Record<string, string> = {
    SERIF: "serif",
    SANS_SERIF: "sans-serif",
    DISPLAY: "display",
    HANDWRITING: "handwriting",
    MONOSPACE: "monospace",
  };
  const defLic = licenseDir === "apache" ? ["LICENSE.txt", "APACHE2"] : licenseDir === "ufl" ? ["UFL.txt", "UFL"] : ["OFL.txt", "OFL"];
  const family = str(metadataText, "name") || slug;
  const designerRaw = str(metadataText, "designer") || "Unknown";
  const category = catMap[str(metadataText, "category") || "SANS_SERIF"] || "sans-serif";
  const subsets = allStr(metadataText, "subsets").filter((s) => s !== "menu");
  let copyright = "";
  const files: FontFileSpec[] = blocks(metadataText, "fonts")
    .map((fb) => {
      const filename = str(fb, "filename");
      if (!filename) return null;
      const cp = str(fb, "copyright");
      if (cp && !copyright) copyright = cp;
      return {
        filename,
        style: str(fb, "style") || "normal",
        weight: num(fb, "weight") || 400,
        fullName: str(fb, "full_name") || family,
        postScriptName: str(fb, "post_script_name") || "",
        isVariable: filename.includes("[") && filename.includes("]"),
        rawUrl: `${RAW_BASE}/${licenseDir}/${slug}/${encodeURIComponent(filename)}`,
      };
    })
    .filter(Boolean) as FontFileSpec[];

  const axes = blocks(metadataText, "axes")
    .map((ab) => {
      const tag = str(ab, "tag");
      const min = num(ab, "min_value");
      const max = num(ab, "max_value");
      if (!tag || min === null || max === null) return null;
      const def = tag === "wght" ? 400 : tag === "wdth" ? 100 : min >= 0 ? min : 0;
      return { tag, min, max, default: def };
    })
    .filter(Boolean) as FontCatalogEntry["axes"];

  const isVariable = axes.length > 0 || files.some((f) => f.isVariable);
  const wght = axes.find((a) => a.tag === "wght");
  const weights =
    isVariable && wght
      ? [100, 200, 300, 400, 500, 600, 700, 800, 900].filter((w) => w >= wght.min && w <= wght.max)
      : [...new Set(files.map((f) => f.weight))].sort((a, b) => a - b);
  const isRtl = subsets.includes("arabic") || subsets.includes("hebrew") || slug.includes("urdu");

  return {
    slug,
    family,
    category,
    tags: ["github-import", isVariable ? "variable" : "static"],
    designers: designerRaw.split(",").map((s) => s.trim()).filter(Boolean),
    copyright,
    license: str(metadataText, "license") || defLic[1],
    licenseDir,
    licenseFile: defLic[0],
    licenseUrl: `${RAW_BASE}/${licenseDir}/${slug}/${defLic[0]}`,
    repoUrl: `https://github.com/google/fonts/tree/main/${licenseDir}/${slug}`,
    dateAdded: str(metadataText, "date_added") || "",
    isVariable,
    isMultilingual: subsets.some((s) => !["latin", "latin-ext", "vietnamese", "symbols", "symbols2", "math"].includes(s)),
    isRtl,
    hasItalic: files.some((f) => f.style === "italic") || axes.some((a) => a.tag === "ital"),
    weights: weights.length ? weights : [400],
    axes,
    subsets,
    subsetLabels: subsets.map((s) => s.replace(/-/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())),
    sampleText: isRtl ? "تصميم الخطوط الحديثة يجمع بين الوضوح والجمال" : "The quick brown fox jumps over the lazy dog — 0123456789",
    files,
    fromLiveLookup: true,
  };
}

export function useTypographyLibrary(options?: {
  client?: CreatorEngineClient;
  onNotify?: (msg: string, isError?: boolean) => void;
}) {
  const client = options?.client;
  const onNotify = options?.onNotify;

  const [backendFonts, setBackendFonts] = useState<FontCatalogEntry[]>(CURATED_FONT_CATALOG);
  const [customFonts, setCustomFonts] = useState<FontCatalogEntry[]>(() => {
    try {
      return JSON.parse(localStorage.getItem(LS_CUSTOM) || "[]") as FontCatalogEntry[];
    } catch {
      return [];
    }
  });
  const [favorites, setFavorites] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem(LS_FAVS) || '["inter","playfairdisplay","notosansarabic"]') as string[];
    } catch {
      return ["inter", "playfairdisplay"];
    }
  });
  const [installedFonts, setInstalledFonts] = useState<Record<string, InstalledFontEntry>>({});
  const [diskBytes, setDiskBytes] = useState(0);
  const [backendOnline, setBackendOnline] = useState<boolean>(false);
  const [downloadingSet, setDownloadingSet] = useState<Set<string>>(() => new Set());
  const [livePreviewEnabled, setLivePreviewEnabled] = useState(false);

  const resolveFileUrl = useCallback(
    (entry: InstalledFontEntry, file: FontFileSpec) => {
      if (client && entry.sourceMode === "backend") {
        return client.getFontFileUrl(entry.licenseDir, entry.slug, file.filename);
      }
      return file.localUrl || file.rawUrl || "";
    },
    [client]
  );

  // Hydrate installed offline fonts from IndexedDB and optionally Creator Engine FastAPI backend
  useEffect(() => {
    let cancelled = false;
    (async () => {
      const merged: Record<string, InstalledFontEntry> = {};
      const idbEntries = await getAllCachedRegistryEntries();
      for (const entry of idbEntries) {
        merged[entry.slug] = { ...entry, sourceMode: entry.sourceMode || "indexeddb" };
      }

      if (client) {
        try {
          const [catRes, instRes, prefsRes] = await Promise.all([
            client.listFonts().catch(() => null),
            client.listInstalledFonts().catch(() => null),
            client.getFontPreferences().catch(() => null),
          ]);
          if (catRes?.data?.fonts?.length && !cancelled) {
            setBackendFonts(catRes.data.fonts as unknown as FontCatalogEntry[]);
          }
          if (instRes?.data && !cancelled) {
            setBackendOnline(true);
            for (const f of instRes.data.fonts || []) {
              const entry = f as unknown as InstalledFontEntry;
              merged[entry.slug] = { ...entry, sourceMode: "backend" };
            }
          }
          if (prefsRes?.data && !cancelled) {
            if (prefsRes.data.favorites?.length) {
              setFavorites(prefsRes.data.favorites);
              localStorage.setItem(LS_FAVS, JSON.stringify(prefsRes.data.favorites));
            }
            if (prefsRes.data.customFonts?.length) {
              setCustomFonts(prefsRes.data.customFonts as unknown as FontCatalogEntry[]);
              localStorage.setItem(LS_CUSTOM, JSON.stringify(prefsRes.data.customFonts));
            }
          }
        } catch {
          if (!cancelled) setBackendOnline(false);
        }
      }

      if (!cancelled) {
        setInstalledFonts(merged);
        const total = Object.values(merged).reduce((sum, e) => {
          const fs = (e.files || []).reduce((s, f) => s + (f.size || 0), 0);
          return sum + fs + (e.licenseSize || 0);
        }, 0);
        setDiskBytes(total);
        await preloadInstalledFonts(Object.values(merged), resolveFileUrl);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [client, resolveFileUrl]);

  const catalogFonts = useMemo(() => {
    const seen = new Set(backendFonts.map((f) => f.slug));
    return [...customFonts.filter((f) => !seen.has(f.slug)), ...backendFonts];
  }, [backendFonts, customFonts]);

  // Optional live CSS2 streaming (OFF by default for strict offline transparency)
  useEffect(() => {
    const id = "ce-optional-google-font-preview";
    let link = document.getElementById(id) as HTMLLinkElement | null;
    if (!livePreviewEnabled) {
      if (link) link.remove();
      return;
    }
    const uncached = catalogFonts.filter((f) => !installedFonts[f.slug]).slice(0, 65);
    if (!uncached.length) {
      if (link) link.remove();
      return;
    }
    const families = uncached.map((f) => `family=${encodeURIComponent(f.family).replace(/%20/g, "+")}`);
    const href = `https://fonts.googleapis.com/css2?${families.join("&")}&display=swap`;
    if (!link) {
      link = document.createElement("link");
      link.id = id;
      link.rel = "stylesheet";
      document.head.appendChild(link);
    }
    if (link.href !== href) link.href = href;
  }, [livePreviewEnabled, catalogFonts, installedFonts]);

  const persistPrefs = useCallback(
    (nextFavs: string[], nextCustom: FontCatalogEntry[]) => {
      localStorage.setItem(LS_FAVS, JSON.stringify(nextFavs));
      localStorage.setItem(LS_CUSTOM, JSON.stringify(nextCustom));
      if (client) {
        client
          .saveFontPreferences({
            favorites: nextFavs,
            customFonts: nextCustom as unknown as Array<Record<string, unknown>>,
          })
          .catch(() => {});
      }
    },
    [client]
  );

  const toggleFavorite = useCallback(
    (slug: string) => {
      setFavorites((prev) => {
        const next = prev.includes(slug) ? prev.filter((x) => x !== slug) : [...prev, slug];
        persistPrefs(next, customFonts);
        return next;
      });
    },
    [customFonts, persistPrefs]
  );

  const recomputeTotalBytes = (map: Record<string, InstalledFontEntry>) =>
    Object.values(map).reduce(
      (sum, e) => sum + (e.files || []).reduce((s, f) => s + (f.size || 0), 0) + (e.licenseSize || 0),
      0
    );

  // Download selected font binaries on demand and preserve official license file
  const downloadFontFiles = useCallback(
    async (font: FontCatalogEntry, filesToDownload: FontFileSpec[]): Promise<InstalledFontEntry | null> => {
      if (!filesToDownload?.length) return null;
      setDownloadingSet((prev) => new Set(prev).add(font.slug));

      try {
        // Preferred path: Creator Engine FastAPI backend (stores on disk under storage/fonts + mirrors to IndexedDB)
        if (client && backendOnline) {
          try {
            const res = await client.downloadFont({
              slug: font.slug,
              family: font.family,
              licenseDir: font.licenseDir,
              licenseFile: font.licenseFile,
              license: font.license,
              copyright: font.copyright,
              designers: font.designers,
              category: font.category,
              isVariable: font.isVariable,
              isMultilingual: font.isMultilingual,
              isRtl: font.isRtl,
              axes: font.axes,
              weights: font.weights,
              subsets: font.subsets,
              files: filesToDownload,
            });
            const entry = { ...(res.data.entry as unknown as InstalledFontEntry), sourceMode: "backend" as const };
            setInstalledFonts((prev) => {
              const next = { ...prev, [entry.slug]: entry };
              setDiskBytes(recomputeTotalBytes(next));
              return next;
            });
            await cacheRegistryEntry(entry);
            await ensureFontFamilyLoaded(entry, resolveFileUrl);
            try {
              const licRes = await client.getFontLicense(entry.slug, entry.licenseDir, entry.licenseFile);
              await cacheLicenseText(entry.slug, licRes.data);
            } catch {
              // already preserved on backend disk
            }
            onNotify?.(`Cached ${font.family} (${res.data.downloadedCount} file(s)) + ${entry.licenseFile} offline.`);
            return entry;
          } catch {
            // Fall through to IndexedDB direct-repo download (e.g. unauthenticated ATELIER showcase session)
          }
        }

        // Direct browser IndexedDB cache fallback (still downloads strictly on demand + preserves license file!)
        const licUrl = `${RAW_BASE}/${font.licenseDir}/${font.slug}/${encodeURIComponent(font.licenseFile)}`;
        let licenseText = "";
        let licenseSize = 0;
        const licResp = await fetch(licUrl);
        if (licResp.ok) {
          licenseText = await licResp.text();
          licenseSize = new TextEncoder().encode(licenseText).length;
          await cacheLicenseText(font.slug, {
            slug: font.slug,
            licenseDir: font.licenseDir,
            licenseFile: font.licenseFile,
            license: font.license,
            source: "github-preserved",
            upstreamUrl: licUrl,
            localCached: true,
            text: licenseText,
          });
        }

        const existing = installedFonts[font.slug];
        const fileMap = new Map<string, FontFileSpec>();
        for (const prev of existing?.files || []) fileMap.set(prev.filename, prev);

        for (const f of filesToDownload) {
          const url = f.rawUrl || `${RAW_BASE}/${font.licenseDir}/${font.slug}/${encodeURIComponent(f.filename)}`;
          const resp = await fetch(url);
          if (!resp.ok) throw new Error(`HTTP ${resp.status} while downloading ${f.filename}`);
          const buf = await resp.arrayBuffer();
          await cacheFontBinary(font.slug, f.filename, buf.slice(0), {
            family: font.family,
            weight: f.weight,
            style: f.style,
            isVariable: f.isVariable,
          });
          fileMap.set(f.filename, { ...f, size: buf.byteLength });
        }

        const entry: InstalledFontEntry = {
          slug: font.slug,
          family: font.family,
          licenseDir: font.licenseDir,
          licenseFile: font.licenseFile,
          license: font.license,
          licenseUpstreamUrl: licUrl,
          licenseSize,
          copyright: font.copyright,
          designers: font.designers,
          category: font.category,
          isVariable: font.isVariable,
          isMultilingual: font.isMultilingual,
          isRtl: font.isRtl,
          axes: font.axes,
          weights: font.weights,
          subsets: font.subsets,
          repoUrl: font.repoUrl,
          downloadedAt: new Date().toISOString(),
          files: [...fileMap.values()].sort((a, b) => a.weight - b.weight || a.style.localeCompare(b.style)),
          sourceMode: "indexeddb",
        };
        await cacheRegistryEntry(entry);
        await ensureFontFamilyLoaded(entry, resolveFileUrl);
        setInstalledFonts((prev) => {
          const next = { ...prev, [entry.slug]: entry };
          setDiskBytes(recomputeTotalBytes(next));
          return next;
        });
        onNotify?.(`Cached ${font.family} (${filesToDownload.length} file(s)) + ${entry.licenseFile} offline in IndexedDB.`);
        return entry;
      } catch (err) {
        onNotify?.(`Download failed for ${font.family}: ${(err as Error).message}`, true);
        return null;
      } finally {
        setDownloadingSet((prev) => {
          const next = new Set(prev);
          next.delete(font.slug);
          return next;
        });
      }
    },
    [client, backendOnline, installedFonts, onNotify, resolveFileUrl]
  );

  const quickDownload = useCallback(
    async (font: FontCatalogEntry) => downloadFontFiles(font, pickDefaultFiles(font)),
    [downloadFontFiles]
  );

  const removeFont = useCallback(
    async (slug: string, filename?: string) => {
      try {
        if (client && installedFonts[slug]?.sourceMode === "backend") {
          await client.removeFont(slug, filename).catch(() => {});
        }
        if (filename) {
          await removeCachedFile(slug, filename);
        } else {
          await removeCachedFamily(slug);
        }
        setInstalledFonts((prev) => {
          const next = { ...prev };
          const entry = next[slug];
          if (entry && filename) {
            const left = (entry.files || []).filter((f) => f.filename !== filename);
            if (left.length === 0) delete next[slug];
            else {
              next[slug] = { ...entry, files: left };
              cacheRegistryEntry(next[slug]).catch(() => {});
            }
          } else {
            delete next[slug];
          }
          setDiskBytes(recomputeTotalBytes(next));
          return next;
        });
        onNotify?.(filename ? `Removed ${filename}` : `Removed ${slug} from offline cache.`);
      } catch (err) {
        onNotify?.((err as Error).message, true);
      }
    },
    [client, installedFonts, onNotify]
  );

  const fetchLicense = useCallback(
    async (font: Pick<FontCatalogEntry, "slug" | "licenseDir" | "licenseFile" | "license">): Promise<LicensePayload> => {
      const cached = await getCachedLicenseText(font.slug);
      if (cached?.text) return { ...cached, localCached: true };

      if (client) {
        try {
          const res = await client.getFontLicense(font.slug, font.licenseDir, font.licenseFile);
          await cacheLicenseText(font.slug, res.data);
          return res.data;
        } catch {
          // fallback to direct official repo read
        }
      }
      const url = `${RAW_BASE}/${font.licenseDir}/${font.slug}/${encodeURIComponent(font.licenseFile)}`;
      const resp = await fetch(url);
      if (!resp.ok) throw new Error(`Could not load ${font.licenseFile} from google/fonts.`);
      const text = await resp.text();
      const payload: LicensePayload = {
        slug: font.slug,
        licenseDir: font.licenseDir,
        licenseFile: font.licenseFile,
        license: font.license,
        source: "github",
        upstreamUrl: url,
        localCached: false,
        text,
      };
      await cacheLicenseText(font.slug, payload);
      return payload;
    },
    [client]
  );

  const lookupFromGitHub = useCallback(
    async (query: string): Promise<FontCatalogEntry | null> => {
      const clean = query.trim();
      if (!clean) return null;

      let found: FontCatalogEntry | null = null;
      if (client && backendOnline) {
        try {
          const res = await client.lookupFontFromGitHub(clean);
          found = res.data.font as unknown as FontCatalogEntry;
        } catch {
          // fall back to direct GitHub raw lookup
        }
      }

      if (!found) {
        const slug = clean.toLowerCase().replace(/[^a-z0-9]/g, "");
        if (!slug) throw new Error("Enter a valid font family name (e.g. Poppins, Montserrat).");
        for (const dir of ["ofl", "apache", "ufl"]) {
          const resp = await fetch(`${RAW_BASE}/${dir}/${slug}/METADATA.pb`);
          if (resp.ok) {
            const text = await resp.text();
            found = parseMetadataPbBrowser(text, dir, slug);
            break;
          }
        }
      }

      if (!found) {
        throw new Error(`"${clean}" was not found in google/fonts (checked ofl/, apache/, ufl/).`);
      }

      if (!catalogFonts.some((f) => f.slug === found!.slug)) {
        const nextCustom = [found, ...customFonts.filter((x) => x.slug !== found!.slug)];
        setCustomFonts(nextCustom);
        persistPrefs(favorites, nextCustom);
      }
      return found;
    },
    [client, backendOnline, catalogFonts, customFonts, favorites, persistPrefs]
  );

  const downloadAllFavorites = useCallback(async () => {
    const missing = favorites
      .map((slug) => catalogFonts.find((f) => f.slug === slug))
      .filter((f): f is FontCatalogEntry => Boolean(f && !installedFonts[f.slug]));
    for (const f of missing) {
      await quickDownload(f);
    }
  }, [favorites, catalogFonts, installedFonts, quickDownload]);

  const buildManifestMarkdown = useCallback(() => {
    const entries = Object.values(installedFonts).sort((a, b) => a.family.localeCompare(b.family));
    const lines = [
      "# Preserved Font Licenses Manifest",
      "",
      `Generated: ${new Date().toISOString()}`,
      "Source Repository: https://github.com/google/fonts (branch: main)",
      "",
    ];
    if (!entries.length) {
      lines.push("_No fonts are currently downloaded offline._");
      return lines.join("\n");
    }
    for (const f of entries) {
      lines.push(`## ${f.family}`);
      lines.push(`- **License:** ${f.license} (\`${f.licenseFile}\`)`);
      lines.push(`- **Repository Folder:** \`${f.licenseDir}/${f.slug}\``);
      lines.push(`- **Designers:** ${(f.designers || []).join(", ") || "Unknown"}`);
      if (f.copyright) lines.push(`- **Copyright:** ${f.copyright}`);
      lines.push(`- **Cached Files:** ${(f.files || []).map((x) => `\`${x.filename}\``).join(", ")}`);
      lines.push("");
    }
    return lines.join("\n");
  }, [installedFonts]);

  return {
    catalogFonts,
    installedFonts,
    favorites,
    diskBytes,
    backendOnline,
    downloadingSet,
    livePreviewEnabled,
    setLivePreviewEnabled,
    toggleFavorite,
    downloadFontFiles,
    quickDownload,
    downloadAllFavorites,
    removeFont,
    fetchLicense,
    lookupFromGitHub,
    resolveFileUrl,
    buildManifestMarkdown,
  };
}
