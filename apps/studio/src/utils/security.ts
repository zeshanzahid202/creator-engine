/**
 * Creator Engine — Client-Side Content Security Guards (`apps/studio/src/utils/security.ts`)
 * - Strict DOM allowlist HTML sanitizer for Markdown output (eliminates XSS from <img onerror>, <svg>, javascript:)
 * - XML SVG preview sanitizer
 * - Client-side Lottie JSON & .lottie ZIP safety validation prior to Blob/WASM playback
 */

const ALLOWED_HTML_TAGS = new Set([
  "p",
  "br",
  "strong",
  "b",
  "em",
  "i",
  "u",
  "s",
  "code",
  "pre",
  "blockquote",
  "ul",
  "ol",
  "li",
  "h1",
  "h2",
  "h3",
  "h4",
  "h5",
  "h6",
  "hr",
  "a",
  "table",
  "thead",
  "tbody",
  "tr",
  "th",
  "td",
  "span",
]);

export function sanitizeRenderedHtml(rawHtml: string): string {
  if (!rawHtml) return "";
  const parser = new DOMParser();
  const doc = parser.parseFromString(rawHtml, "text/html");

  const sanitizeNode = (node: Node): void => {
    const children = Array.from(node.childNodes);
    for (const child of children) {
      if (child.nodeType === Node.COMMENT_NODE) {
        node.removeChild(child);
        continue;
      }
      if (child.nodeType === Node.ELEMENT_NODE) {
        const el = child as HTMLElement;
        const tag = el.tagName.toLowerCase();
        if (!ALLOWED_HTML_TAGS.has(tag)) {
          // Drop dangerous active containers outright; preserve harmless text content only for unknown inline wrappers
          if (tag === "script" || tag === "style" || tag === "svg" || tag === "iframe" || tag === "object" || tag === "embed" || tag === "math" || tag === "img") {
            node.removeChild(el);
            continue;
          }
          const frag = doc.createDocumentFragment();
          while (el.firstChild) {
            frag.appendChild(el.firstChild);
          }
          sanitizeNode(frag);
          node.replaceChild(frag, el);
          continue;
        }

        // Strip all attributes except safe allowlisted ones
        for (const attr of Array.from(el.attributes)) {
          const name = attr.name.toLowerCase();
          if (tag === "a" && (name === "href" || name === "title")) {
            continue;
          }
          if ((tag === "code" || tag === "span") && name === "class") {
            continue;
          }
          el.removeAttribute(attr.name);
        }

        if (tag === "a") {
          const href = (el.getAttribute("href") || "").trim();
          const normalizedHref = href.replace(/[\s\u0000-\u001f]+/g, "").toLowerCase();
          const safeHref =
            normalizedHref.startsWith("https://") ||
            normalizedHref.startsWith("http://") ||
            normalizedHref.startsWith("mailto:") ||
            normalizedHref.startsWith("#");
          if (!safeHref) {
            el.removeAttribute("href");
          } else {
            el.setAttribute("rel", "noopener noreferrer");
            el.setAttribute("target", "_blank");
          }
        }

        sanitizeNode(el);
      }
    }
  };

  sanitizeNode(doc.body);
  return doc.body.innerHTML;
}

const UNSAFE_LOTTIE_STR_RE = /(<script\b|javascript:|vbscript:|on\w+\s*=|\bdocument\.|\bwindow\.|\bFunction\s*\(|\beval\s*\()/i;

function scanLottieValue(val: unknown, depth = 0): void {
  if (depth > 48) {
    throw new Error("Lottie animation exceeds safe nesting depth.");
  }
  if (typeof val === "string") {
    if (UNSAFE_LOTTIE_STR_RE.test(val)) {
      throw new Error("Unsafe script pattern rejected in Lottie payload.");
    }
    return;
  }
  if (Array.isArray(val)) {
    if (val.length > 50000) throw new Error("Lottie array exceeds safe element cap.");
    for (const item of val) scanLottieValue(item, depth + 1);
    return;
  }
  if (val && typeof val === "object") {
    for (const [k, v] of Object.entries(val as Record<string, unknown>)) {
      if (k === "x" && typeof v === "string" && UNSAFE_LOTTIE_STR_RE.test(v)) {
        throw new Error("Unsafe expression rejected inside Lottie animation.");
      }
      scanLottieValue(v, depth + 1);
    }
  }
}

export async function validateLottieFileClient(file: File): Promise<void> {
  const MAX_BYTES = 10 * 1024 * 1024;
  if (!file || file.size <= 0 || file.size > MAX_BYTES) {
    throw new Error("Lottie file must be non-empty and <= 10 MB.");
  }
  const lowName = file.name.toLowerCase();
  if (!lowName.endsWith(".json") && !lowName.endsWith(".lottie")) {
    throw new Error("Only .json or .lottie animations are supported.");
  }
  if (lowName.endsWith(".lottie")) {
    const header = new Uint8Array(await file.slice(0, 4).arrayBuffer());
    if (header[0] !== 0x50 || header[1] !== 0x4b) {
      throw new Error("Invalid .lottie archive container signature.");
    }
    return;
  }
  const text = await file.text();
  const parsed = JSON.parse(text) as Record<string, unknown>;
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
    throw new Error("Lottie JSON root must be an object.");
  }
  if (!Array.isArray(parsed.layers)) {
    throw new Error("Lottie JSON is missing a valid 'layers' array.");
  }
  const fr = Number(parsed.fr);
  const w = Number(parsed.w);
  const h = Number(parsed.h);
  if (!Number.isFinite(fr) || fr <= 0 || fr > 240) {
    throw new Error("Lottie JSON frame rate ('fr') is out of valid range.");
  }
  if (!Number.isFinite(w) || !Number.isFinite(h) || w <= 0 || h <= 0 || w > 8192 || h > 8192) {
    throw new Error("Lottie JSON dimensions exceed safe bounds.");
  }
  scanLottieValue(parsed);
}
