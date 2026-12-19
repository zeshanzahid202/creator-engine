import {
  cacheFontBinary,
  cacheLicenseText,
  getCachedFontBinary,
  getCachedLicenseText,
} from "./fontCache";
import type { FontCatalogEntry, FontFileSpec, InstalledFontEntry } from "./fontTypes";

const loadedFaceKeys = new Set<string>();
const loadedFamilies = new Set<string>();
const loadingPromises = new Map<string, Promise<boolean>>();

function getFontFaceDescriptors(entry: { axes?: FontCatalogEntry["axes"] }, file: FontFileSpec): FontFaceDescriptors {
  const style = file.style === "italic" ? "italic" : "normal";
  const desc: FontFaceDescriptors = { style, display: "swap" };
  if (file.isVariable && Array.isArray(entry.axes) && entry.axes.length > 0) {
    const wght = entry.axes.find((a) => a.tag === "wght");
    desc.weight = wght ? `${wght.min} ${wght.max}` : String(file.weight || 400);
    const wdth = entry.axes.find((a) => a.tag === "wdth");
    if (wdth) desc.stretch = `${wdth.min}% ${wdth.max}%`;
  } else {
    desc.weight = String(file.weight || 400);
  }
  return desc;
}

export async function ensureFontFamilyLoaded(
  entry: InstalledFontEntry,
  resolveFileUrl?: (entry: InstalledFontEntry, file: FontFileSpec) => string
): Promise<boolean> {
  if (!entry?.files?.length) return false;
  const loadKey = `${entry.slug}:${entry.files.map((f) => f.filename).sort().join(",")}`;
  if (loadedFamilies.has(loadKey)) return true;
  const pending = loadingPromises.get(loadKey);
  if (pending) return pending;

  const task = (async () => {
    try {
      await Promise.all(
        entry.files.map(async (file) => {
          const faceKey = `${entry.slug}::${file.filename}`;
          if (loadedFaceKeys.has(faceKey)) return;

          let buffer = await getCachedFontBinary(entry.slug, file.filename);
          if (!buffer) {
            const url = resolveFileUrl ? resolveFileUrl(entry, file) : file.localUrl;
            if (url) {
              const resp = await fetch(url);
              if (!resp.ok) throw new Error(`Failed to fetch font binary ${file.filename}`);
              buffer = await resp.arrayBuffer();
              await cacheFontBinary(entry.slug, file.filename, buffer.slice(0), {
                family: entry.family,
                weight: file.weight,
                style: file.style,
                isVariable: file.isVariable,
              });
            }
          }
          if (!buffer) return;

          const descriptors = getFontFaceDescriptors(entry, file);
          const fontFace = new FontFace(entry.family, buffer, descriptors);
          await fontFace.load();
          document.fonts.add(fontFace);
          loadedFaceKeys.add(faceKey);
        })
      );
      loadedFamilies.add(loadKey);
      return true;
    } catch {
      return false;
    } finally {
      loadingPromises.delete(loadKey);
    }
  })();

  loadingPromises.set(loadKey, task);
  return task;
}

export async function preloadInstalledFonts(
  list: InstalledFontEntry[],
  resolveFileUrl?: (entry: InstalledFontEntry, file: FontFileSpec) => string
): Promise<void> {
  if (!Array.isArray(list) || !list.length) return;
  await Promise.allSettled(list.map((entry) => ensureFontFamilyLoaded(entry, resolveFileUrl)));
}

export async function loadFaceForCanvas(family: string, weight: string | number = 400, italic = false, size = 48): Promise<void> {
  const fontSpec = `${italic ? "italic " : ""}${weight} ${Math.max(12, size)}px "${family}"`;
  try {
    await document.fonts.load(fontSpec);
  } catch {
    // Fallback font will render
  }
}

export function generateFontFaceCss(
  entry: Pick<InstalledFontEntry | FontCatalogEntry, "family" | "slug" | "license" | "licenseDir" | "licenseFile" | "copyright" | "axes" | "files">,
  mode: "local" | "relative" = "local",
  apiBase = "/api/v1/fonts"
): string {
  const lines = [
    `/* ${entry.family} — ${entry.license} (${entry.licenseFile})`,
    ` * Source: https://github.com/google/fonts/tree/main/${entry.licenseDir}/${entry.slug}`,
    entry.copyright ? ` * ${entry.copyright}` : null,
    ` */`,
  ].filter(Boolean) as string[];

  for (const file of entry.files || []) {
    const desc = getFontFaceDescriptors(entry, file);
    const srcPath =
      mode === "relative"
        ? `./fonts/${entry.slug}/${file.filename}`
        : file.localUrl ||
          `${apiBase}/file/${encodeURIComponent(entry.licenseDir)}/${encodeURIComponent(entry.slug)}/${encodeURIComponent(file.filename)}`;
    lines.push(`@font-face {`);
    lines.push(`  font-family: '${entry.family}';`);
    lines.push(`  font-style: ${desc.style};`);
    lines.push(`  font-weight: ${desc.weight};`);
    if (desc.stretch) lines.push(`  font-stretch: ${desc.stretch};`);
    lines.push(`  font-display: swap;`);
    lines.push(`  src: url('${srcPath}') format('truetype');`);
    lines.push(`}`);
    lines.push("");
  }
  return lines.join("\n");
}

// Zero-dependency stored ZIP builder (CRC32 + PKZIP spec) for offline font + license pack export
const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {
    let c = i;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    table[i] = c >>> 0;
  }
  return table;
})();

function crc32(bytes: Uint8Array): number {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) {
    c = CRC_TABLE[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

function buildStoredZip(files: Array<{ name: string; data: Uint8Array }>): Blob {
  const encoder = new TextEncoder();
  const localParts: Uint8Array[] = [];
  const centralParts: Uint8Array[] = [];
  let offset = 0;

  for (const file of files) {
    const nameBytes = encoder.encode(file.name);
    const data = file.data;
    const crc = crc32(data);

    const local = new Uint8Array(30 + nameBytes.length);
    const lv = new DataView(local.buffer);
    lv.setUint32(0, 0x04034b50, true);
    lv.setUint16(4, 20, true);
    lv.setUint16(6, 0x0800, true); // UTF-8
    lv.setUint16(8, 0, true); // store (no compression)
    lv.setUint32(14, crc, true);
    lv.setUint32(18, data.length, true);
    lv.setUint32(22, data.length, true);
    lv.setUint16(26, nameBytes.length, true);
    local.set(nameBytes, 30);

    const central = new Uint8Array(46 + nameBytes.length);
    const cv = new DataView(central.buffer);
    cv.setUint32(0, 0x02014b50, true);
    cv.setUint16(4, 20, true);
    cv.setUint16(6, 20, true);
    cv.setUint16(8, 0x0800, true);
    cv.setUint16(10, 0, true);
    cv.setUint32(16, crc, true);
    cv.setUint32(20, data.length, true);
    cv.setUint32(24, data.length, true);
    cv.setUint16(28, nameBytes.length, true);
    cv.setUint32(42, offset, true);
    central.set(nameBytes, 46);

    localParts.push(local, data);
    centralParts.push(central);
    offset += local.length + data.length;
  }

  const centralSize = centralParts.reduce((s, p) => s + p.length, 0);
  const eocd = new Uint8Array(22);
  const ev = new DataView(eocd.buffer);
  ev.setUint32(0, 0x06054b50, true);
  ev.setUint16(8, files.length, true);
  ev.setUint16(10, files.length, true);
  ev.setUint32(12, centralSize, true);
  ev.setUint32(16, offset, true);

  return new Blob([...localParts, ...centralParts, eocd] as BlobPart[], { type: "application/zip" });
}

export async function exportOfflineFontPackZip(
  installedEntries: InstalledFontEntry[],
  resolveFileUrl?: (entry: InstalledFontEntry, file: FontFileSpec) => string,
  manifestMarkdown = ""
): Promise<Blob> {
  const encoder = new TextEncoder();
  const entries: Array<{ name: string; data: Uint8Array }> = [];
  const cssParts: string[] = [];
  const manifestFamilies: Array<Record<string, unknown>> = [];

  for (const entry of installedEntries) {
    const folder = `fonts/${entry.slug}`;

    for (const file of entry.files || []) {
      let buf = await getCachedFontBinary(entry.slug, file.filename);
      if (!buf) {
        const url = resolveFileUrl ? resolveFileUrl(entry, file) : file.localUrl;
        if (url) {
          const resp = await fetch(url);
          if (resp.ok) buf = await resp.arrayBuffer();
        }
      }
      if (buf) {
        entries.push({ name: `${folder}/${file.filename}`, data: new Uint8Array(buf) });
      }
    }

    let licRecord = await getCachedLicenseText(entry.slug);
    if (!licRecord?.text && entry.licenseLocalUrl) {
      try {
        const resp = await fetch(entry.licenseLocalUrl);
        if (resp.ok) {
          const text = await resp.text();
          licRecord = {
            slug: entry.slug,
            licenseDir: entry.licenseDir,
            licenseFile: entry.licenseFile,
            license: entry.license,
            source: "disk",
            localCached: true,
            text,
          };
          await cacheLicenseText(entry.slug, licRecord);
        }
      } catch {
        // continue
      }
    }
    if (licRecord?.text) {
      entries.push({ name: `${folder}/${entry.licenseFile || "LICENSE.txt"}`, data: encoder.encode(licRecord.text) });
    }

    cssParts.push(generateFontFaceCss(entry, "relative"));
    manifestFamilies.push({
      family: entry.family,
      slug: entry.slug,
      license: entry.license,
      licenseFile: `${folder}/${entry.licenseFile}`,
      copyright: entry.copyright,
      designers: entry.designers,
      repoUrl: entry.repoUrl,
      files: (entry.files || []).map((f) => `${folder}/${f.filename}`),
    });
  }

  entries.push({ name: "fonts.css", data: encoder.encode(cssParts.join("\n")) });
  entries.push({
    name: "manifest.json",
    data: encoder.encode(
      JSON.stringify(
        {
          exportedAt: new Date().toISOString(),
          sourceRepository: "https://github.com/google/fonts",
          familyCount: manifestFamilies.length,
          families: manifestFamilies,
        },
        null,
        2
      )
    ),
  });

  if (manifestMarkdown) {
    entries.push({ name: "LICENSES-SUMMARY.md", data: encoder.encode(manifestMarkdown) });
  }

  return buildStoredZip(entries);
}

export function triggerBlobDownload(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1500);
}
