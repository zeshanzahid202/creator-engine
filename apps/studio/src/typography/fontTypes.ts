export interface FontAxis {
  tag: string;
  min: number;
  max: number;
  default: number;
}

export interface FontFileSpec {
  filename: string;
  style: "normal" | "italic" | string;
  weight: number;
  fullName?: string;
  postScriptName?: string;
  isVariable: boolean;
  rawUrl?: string;
  size?: number;
  localUrl?: string;
}

export interface FontCatalogEntry {
  slug: string;
  family: string;
  category: "serif" | "sans-serif" | "display" | "handwriting" | "monospace" | string;
  tags: string[];
  designers: string[];
  copyright: string;
  license: "OFL" | "APACHE2" | "UFL" | string;
  licenseDir: "ofl" | "apache" | "ufl" | string;
  licenseFile: string;
  licenseUrl: string;
  repoUrl: string;
  metadataUrl?: string;
  dateAdded?: string;
  isVariable: boolean;
  isMultilingual: boolean;
  isRtl: boolean;
  hasItalic: boolean;
  weights: number[];
  axes: FontAxis[];
  subsets: string[];
  subsetLabels: string[];
  languages?: string[];
  sampleText: string;
  files: FontFileSpec[];
  fromLiveLookup?: boolean;
}

export interface InstalledFontEntry {
  slug: string;
  family: string;
  licenseDir: string;
  licenseFile: string;
  license: string;
  licenseLocalUrl?: string;
  licenseUpstreamUrl?: string;
  licenseSize: number;
  extraNotices?: string[];
  copyright: string;
  designers: string[];
  category: string;
  isVariable: boolean;
  isMultilingual: boolean;
  isRtl: boolean;
  axes: FontAxis[];
  weights: number[];
  subsets: string[];
  repoUrl: string;
  downloadedAt: string;
  files: FontFileSpec[];
  sourceMode?: "backend" | "indexeddb";
}

export interface LicensePayload {
  slug: string;
  licenseDir: string;
  licenseFile: string;
  license: string;
  source: string;
  upstreamUrl?: string;
  localCached: boolean;
  text: string;
}

export interface CanvasTypographyApplyOptions {
  weight?: number;
  italic?: boolean;
  letterSpacing?: number;
  direction?: "ltr" | "rtl";
  variationSettings?: Record<string, number>;
}
