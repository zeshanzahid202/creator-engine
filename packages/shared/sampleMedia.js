/**
 * Self-contained procedural SVG preview assets for Creator Engine offline demos.
 * Zero external image dependencies or third-party stock CDN calls.
 */

function createStudioSvgDataUri(title, subtitle, accentStart, accentEnd) {
  const svg = [
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450" width="800" height="450">`,
    `<defs><linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">`,
    `<stop offset="0%" stop-color="${accentStart}"/>`,
    `<stop offset="100%" stop-color="${accentEnd}"/>`,
    `</linearGradient></defs>`,
    `<rect width="800" height="450" fill="#101116"/>`,
    `<rect x="24" y="24" width="752" height="402" rx="18" fill="url(#g)" fill-opacity="0.22" stroke="url(#g)" stroke-opacity="0.55" stroke-width="2"/>`,
    `<circle cx="635" cy="145" r="78" fill="url(#g)" fill-opacity="0.32"/>`,
    `<rect x="64" y="278" width="240" height="14" rx="7" fill="#F0F0F6" fill-opacity="0.72"/>`,
    `<rect x="64" y="308" width="160" height="10" rx="5" fill="#9698AF" fill-opacity="0.65"/>`,
    `<text x="64" y="138" fill="#F0F0F6" font-family="system-ui, -apple-system, sans-serif" font-size="30" font-weight="700">${title}</text>`,
    `<text x="64" y="176" fill="#9698AF" font-family="monospace" font-size="16">${subtitle}</text>`,
    `</svg>`,
  ].join("");
  return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
}

export const DEFAULT_PREVIEW_FRAME = createStudioSvgDataUri(
  "Creator Engine Canvas",
  "16:9 / 9:16 Deterministic Preview",
  "#7650D7",
  "#49D5DF"
);

export const DEFAULT_STUDIO_THUMBS = [
  createStudioSvgDataUri("Scene Timeline 01", "Multi-format Render Master", "#7650D7", "#49D5DF"),
  createStudioSvgDataUri("Brand Kit Pack", "Deterministic Token Validation", "#168E9A", "#A18AFF"),
  createStudioSvgDataUri("Reframe Sequence", "9:16 Vertical Safe Frame", "#4F46E5", "#06B6D4"),
  createStudioSvgDataUri("Export Pipeline", "WebM VP9 / MP4 OpenH264", "#9333EA", "#10B981"),
];
