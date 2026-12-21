// Minimal, local-only context collection for an image element.
//
// Collects alt text, accessible labels, nearby captions, associated headings,
// page title, hostname and path. Does not download page content, does not send
// data anywhere, and does not persist raw text.

export const CONTEXT_INTELLIGENCE_VERSION = "pornguard-context-intelligence/1";

const ADULT_KEYWORDS = ["porn", "xxx", "nsfw", "nude", "sex", "erotic", "hentai", "onlyfans"];
const ORDINARY_KEYWORDS = ["family", "portrait", "sport", "beach", "fashion", "medical", "education", "news", "travel"];

function normalizeText(value) {
  if (typeof value !== "string") return null;
  const trimmed = value.replace(/\s+/g, " ").trim();
  return trimmed.length > 0 ? trimmed.slice(0, 240) : null;
}

function countKeywords(text, list) {
  if (!text) return 0;
  const lower = text.toLowerCase();
  let count = 0;
  for (const kw of list) {
    if (lower.includes(kw)) count += 1;
  }
  return count;
}

function nearestHeading(img, root) {
  let node = img && img.parentElement;
  let depth = 0;
  while (node && depth < 6) {
    let prev = node.previousElementSibling;
    while (prev) {
      const tag = (prev.tagName || "").toLowerCase();
      if (tag === "h1" || tag === "h2" || tag === "h3" || tag === "h4") {
        return normalizeText(prev.textContent);
      }
      prev = prev.previousElementSibling;
    }
    node = node.parentElement;
    depth += 1;
  }
  try {
    const h = (root || document).querySelector("h1, h2");
    return h ? normalizeText(h.textContent) : null;
  } catch (e) {
    return null;
  }
}

function nearestCaption(img) {
  try {
    if (img && typeof img.closest === "function") {
      const fig = img.closest("figure");
      if (fig) {
        const cap = fig.querySelector("figcaption");
        if (cap) return normalizeText(cap.textContent);
      }
    }
  } catch (e) {}
  // sibling caption-like elements
  try {
    let sib = img && img.nextElementSibling;
    while (sib) {
      const tag = (sib.tagName || "").toLowerCase();
      if (tag === "figcaption" || tag === "caption" || (sib.getAttribute && sib.getAttribute("role") === "caption")) {
        return normalizeText(sib.textContent);
      }
      sib = sib.nextElementSibling;
    }
  } catch (e) {}
  return null;
}

export function collectContextForImage(img, doc) {
  const d = doc || (typeof document !== "undefined" ? document : null);
  const altText = img && typeof img.alt === "string" ? normalizeText(img.alt) : null;
  const ariaLabel = img && typeof img.getAttribute === "function" ? normalizeText(img.getAttribute("aria-label")) : null;
  const caption = nearestCaption(img);
  const heading = nearestHeading(img, d);
  const pageTitle = d && d.title ? normalizeText(d.title) : null;
  let hostname = null;
  let path = null;
  try {
    if (typeof location !== "undefined") {
      hostname = location.hostname || null;
      path = location.pathname || null;
    }
  } catch (e) {}
  const combined = [altText, ariaLabel, caption, heading, pageTitle].filter(Boolean).join(" ");
  const adult = countKeywords(combined, ADULT_KEYWORDS);
  const ordinary = countKeywords(combined, ORDINARY_KEYWORDS);
  const available = Boolean(altText || ariaLabel || caption || heading || pageTitle || hostname);
  let quality = "none";
  if (available) {
    const signalCount = [altText, ariaLabel, caption, heading, pageTitle].filter(Boolean).length;
    if (signalCount >= 3) quality = "high";
    else if (signalCount >= 2) quality = "medium";
    else quality = "low";
  }
  return {
    available,
    quality,
    source: "dom",
    signals: { altText, ariaLabel, caption, heading, pageTitle, hostname, path },
    keywords: { adult, ordinary },
    domainCategory: "unknown",
    ephemeral: true,
  };
}
