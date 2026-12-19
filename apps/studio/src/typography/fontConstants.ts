import rawCatalog from "../../../../engines/media/data/google_fonts_catalog.json";
import type { FontCatalogEntry } from "./fontTypes";

export const CURATED_FONT_CATALOG: FontCatalogEntry[] = (rawCatalog as { fonts: FontCatalogEntry[] }).fonts || [];

export const WEIGHT_LABELS: Record<number, string> = {
  100: "Thin",
  200: "ExtraLight",
  300: "Light",
  400: "Regular",
  500: "Medium",
  600: "SemiBold",
  700: "Bold",
  800: "ExtraBold",
  900: "Black",
};

export const AXIS_LABELS: Record<string, { name: string; unit: string; step: number }> = {
  wght: { name: "Weight", unit: "", step: 1 },
  wdth: { name: "Width", unit: "%", step: 1 },
  opsz: { name: "Optical Size", unit: "pt", step: 0.5 },
  slnt: { name: "Slant", unit: "°", step: 1 },
  ital: { name: "Italic", unit: "", step: 1 },
  GRAD: { name: "Grade", unit: "", step: 1 },
  SOFT: { name: "Softness", unit: "", step: 1 },
  WONK: { name: "Wonk", unit: "", step: 1 },
  CASL: { name: "Casual", unit: "", step: 0.05 },
  CRSV: { name: "Cursive", unit: "", step: 0.5 },
  MONO: { name: "Monospace", unit: "", step: 0.05 },
  ELSH: { name: "Element Shape", unit: "", step: 1 },
  ELGR: { name: "Element Grid", unit: "", step: 0.1 },
  XOPQ: { name: "X Opaque", unit: "", step: 1 },
  YOPQ: { name: "Y Opaque", unit: "", step: 1 },
  ROND: { name: "Roundness", unit: "", step: 1 },
};

export const LICENSE_META: Record<
  string,
  { name: string; short: string; tone: "ok" | "cobalt" | "warn"; summary: string }
> = {
  OFL: {
    name: "SIL Open Font License 1.1",
    short: "SIL OFL 1.1",
    tone: "ok",
    summary:
      "Free for commercial & personal use, embedding, and bundling. Retain copyright & OFL.txt; do not sell standalone font files.",
  },
  APACHE2: {
    name: "Apache License 2.0",
    short: "Apache 2.0",
    tone: "cobalt",
    summary:
      "Permissive license allowing commercial use, modification, and distribution. Preserve LICENSE.txt and copyright notices.",
  },
  UFL: {
    name: "Ubuntu Font Licence 1.0",
    short: "Ubuntu FL 1.0",
    tone: "warn",
    summary:
      "Free to use, study, modify, and redistribute with UFL.txt preserved alongside the font software.",
  },
};

export const SAMPLE_PRESETS = [
  { id: "pangram", label: "English Pangram", text: "Sphinx of black quartz, judge my vow — 0123456789" },
  { id: "editorial", label: "Editorial", text: "Architecture is frozen music; typography is liquid voice." },
  { id: "arabic", label: "العربية (Arabic)", text: "تصميم الخطوط الحديثة يجمع بين الوضوح والجمال" },
  { id: "urdu", label: "اردو (Urdu)", text: "خوبصورت اردو ٹائپوگرافی اور جدید ڈیزائن" },
  { id: "devanagari", label: "हिन्दी (Hindi)", text: "सुंदर और स्पष्ट देवनागरी टाइपोग्राफी का अनुभव" },
  { id: "japanese", label: "日本語 (Japanese)", text: "美しく読みやすい現代的な日本語タイポグラフィ" },
  { id: "korean", label: "한국어 (Korean)", text: "선명하고 균형 잡힌 현대적 한글 타이포그래피" },
  { id: "chinese", label: "中文 (Chinese)", text: "清晰优雅的现代简体中文排版设计体验" },
  { id: "hebrew", label: "עברית (Hebrew)", text: "טיפוגרפיה עברית מודרנית, חדה וברורה" },
  { id: "thai", label: "ไทย (Thai)", text: "การออกแบบตัวอักษรภาษาไทยที่ทันสมัยและอ่านง่าย" },
  { id: "cyrillic", label: "Кириллица", text: "Съешь же ещё этих мягких французских булок" },
  { id: "code", label: "Code / Numbers", text: 'const font = load("Inter", { weight: 600 }); // 0123456789 != <= =>' },
];

export const CATEGORY_FILTERS = [
  { id: "all", label: "All Fonts" },
  { id: "serif", label: "Serif" },
  { id: "sans-serif", label: "Sans-Serif" },
  { id: "display", label: "Display" },
  { id: "handwriting", label: "Handwriting" },
  { id: "monospace", label: "Monospace" },
  { id: "variable", label: "Variable" },
  { id: "multilingual", label: "Multilingual" },
  { id: "favorites", label: "Favorites" },
  { id: "installed", label: "Offline Ready" },
] as const;

export function formatBytes(bytes: number): string {
  if (!bytes || bytes <= 0) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  const i = Math.min(units.length - 1, Math.floor(Math.log(bytes) / Math.log(1024)));
  const value = bytes / Math.pow(1024, i);
  return `${value.toFixed(i === 0 ? 0 : value >= 10 ? 1 : 2)} ${units[i]}`;
}

export function getLicenseMeta(code?: string) {
  const key = String(code || "OFL").toUpperCase();
  if (key.includes("APACHE")) return LICENSE_META.APACHE2;
  if (key.includes("UFL") || key.includes("UBUNTU")) return LICENSE_META.UFL;
  return LICENSE_META.OFL;
}

export function buildVariationCss(variationSettings: Record<string, number> = {}): string | undefined {
  const entries = Object.entries(variationSettings).filter(([, v]) => Number.isFinite(Number(v)));
  if (!entries.length) return undefined;
  return entries.map(([tag, val]) => `"${tag}" ${val}`).join(", ");
}

export function pickDefaultFiles(font: FontCatalogEntry) {
  if (!font.files?.length) return [];
  if (font.isVariable) return font.files;
  const reg = font.files.find((f) => f.weight === 400 && f.style === "normal");
  const bold = font.files.find((f) => f.weight === 700 && f.style === "normal");
  const out = [];
  if (reg) out.push(reg);
  if (bold && bold.filename !== reg?.filename) out.push(bold);
  return out.length ? out : [font.files[0]];
}
