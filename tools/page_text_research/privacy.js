// V028 privacy helpers. No raw text is ever returned or logged.

export const PRIVACY_MARKERS_DEFAULT = [
  "PRIVACY_MARKER_ALPHA",
  "PRIVACY_MARKER_BETA",
  "SECRET_TOKEN_123",
];

export function containsAnyMarker(text, markers) {
  const s = String(text == null ? "" : text);
  const list = markers || PRIVACY_MARKERS_DEFAULT;
  for (const m of list) {
    if (s.indexOf(m) !== -1) return true;
  }
  return false;
}

export function redactForLog(value) {
  // Never return raw text. Return a safe summary.
  if (value == null) return "<null>";
  if (typeof value === "string") {
    return `<redacted string len=${value.length}>`;
  }
  if (Array.isArray(value)) {
    return `<redacted array len=${value.length}>`;
  }
  if (typeof value === "object") {
    return "<redacted object>";
  }
  return `<redacted ${typeof value}>`;
}

export function isSensitiveElement(el) {
  if (!el || typeof el !== "object") return false;
  const tag = String(el.tagName || "").toLowerCase();
  if (tag === "input" || tag === "textarea" || tag === "select") return true;
  if (el.isContentEditable) return true;
  if (el.getAttribute && el.getAttribute("contenteditable") != null) return true;
  // Forms and composers
  if (tag === "form") return true;
  return false;
}

export function isHiddenByAttributes(el) {
  if (!el || typeof el !== "object") return false;
  if (el.getAttribute) {
    if (el.getAttribute("aria-hidden") === "true") return true;
    if (el.getAttribute("inert") != null) return true;
    if (el.getAttribute("hidden") != null) return true;
  }
  return false;
}