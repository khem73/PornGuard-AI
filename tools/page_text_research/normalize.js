// V028 local webpage-text research module.
// Normalization helpers. Pure functions, no DOM, no network, no storage.
// Research-only. Not used by production blocking.

const ZERO_WIDTH = /[\u200B-\u200D\uFEFF]/g;

export function normalizeUnicode(text) {
  return String(text == null ? "" : text).normalize("NFKC");
}

export function normalizeCase(text) {
  return String(text == null ? "" : text).toLowerCase();
}

export function normalizeWhitespace(text) {
  return String(text == null ? "" : text)
    .replace(/\s+/g, " ")
    .trim();
}

export function stripZeroWidth(text) {
  return String(text == null ? "" : text).replace(ZERO_WIDTH, "");
}

export function stripHtmlArtifacts(text) {
  // Remove tags and common HTML entities residue. Text is already extracted,
  // but defensive cleanup keeps the pipeline robust.
  let s = String(text == null ? "" : text);
  s = s.replace(/<[^>]*>/g, " ");
  s = s.replace(/&nbsp;/gi, " ");
  s = s.replace(/&amp;/gi, "&");
  s = s.replace(/&lt;/gi, "<");
  s = s.replace(/&gt;/gi, ">");
  s = s.replace(/&quot;/gi, '"');
  s = s.replace(/&#39;/gi, "'");
  return s;
}

export function normalizeUrls(text) {
  // Replace URLs with a stable placeholder token so they do not dominate
  // the vocabulary. The placeholder is a normal token.
  return String(text == null ? "" : text).replace(
    /\b(?:https?:\/\/|www\.)\S+/gi,
    " urltoken "
  );
}

export const DEFAULT_NORMALIZE_OPTIONS = {
  unicode: true,
  lowerCase: true,
  stripHtml: true,
  normalizeUrls: true,
  collapseWhitespace: true,
};

export function normalizeText(text, options) {
  const opts = { ...DEFAULT_NORMALIZE_OPTIONS, ...(options || {}) };
  let s = String(text == null ? "" : text);
  if (opts.unicode) s = normalizeUnicode(s);
  s = stripZeroWidth(s);
  if (opts.stripHtml) s = stripHtmlArtifacts(s);
  if (opts.normalizeUrls) s = normalizeUrls(s);
  if (opts.lowerCase) s = normalizeCase(s);
  if (opts.collapseWhitespace) s = normalizeWhitespace(s);
  return s;
}