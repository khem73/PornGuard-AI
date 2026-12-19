// PornGuard AI keyword and text matching: pure functions only, no browser API.
//
// Matching is whole-token after normalization. A null, missing or empty input
// is "unknown", never "safe". A valid input with no hit is "no-match".

export const URL_KEYWORDS = [
  "porn",
  "porno",
  "xxx",
  "nude",
  "nudes",
  "naked",
  "hentai",
  "nsfw",
  "milf",
  "onlyfans",
  "camgirl",
  "sextape",
];

// Extra terms for text and URL matching. They are not added to the browser
// DNR regex, whose compiled size must stay small. Latin accents are removed by
// normalizeText, so "pornografía" matches "pornografia".
export const EXTRA_TERMS = [
  "pornografia",
  "pornographie",
  "pornografico",
  "pornografica",
  "desnudo",
  "desnuda",
  "nackt",
  "nackte",
  "порно",
  "адалт",
  "アダルト",
  "ヌード",
  "色情",
  "裸体",
  "야동",
];

export const TEXT_KEYWORDS = [...URL_KEYWORDS, ...EXTRA_TERMS];

const ZERO_WIDTH = /[\u00AD\u200B-\u200D\u2060\uFEFF]/g;
const LEET_DIGITS = { 0: "o", 1: "i", 3: "e", 4: "a", 5: "s", 7: "t" };

function foldToken(token) {
  if (!/[a-z]/.test(token) || !/[013457]/.test(token)) return token;
  return token.replace(/[013457]/g, (digit) => LEET_DIGITS[digit] || digit);
}

// NFKC, lower case, remove accents and zero-width characters, turn separators
// into spaces, then fold common digit-for-letter forms inside mixed tokens.
export function normalizeText(value) {
  if (typeof value !== "string") return "";
  let text = value.normalize("NFKC").toLowerCase();
  text = text.replace(ZERO_WIDTH, "");
  text = text.normalize("NFD").replace(/\p{M}+/gu, "");
  text = text.replace(/[_\-./\\]+/g, " ");
  text = text.replace(/[^\p{L}\p{N}]+/gu, " ");
  return text
    .split(/\s+/)
    .filter(Boolean)
    .map(foldToken)
    .join(" ");
}

export function tokenize(value) {
  const normalized = normalizeText(value);
  return normalized ? normalized.split(" ") : [];
}

export function keywordMatch(value, words = TEXT_KEYWORDS) {
  if (typeof value !== "string" || !value.trim()) {
    return { state: "unknown", reason: "empty-text", matches: [] };
  }
  const normalized = normalizeText(value);
  if (!normalized) return { state: "unknown", reason: "empty-text", matches: [] };

  const tokens = normalized.split(" ");
  const tokenSet = new Set(tokens);
  const singles = new Set();
  const phrases = [];
  for (const word of Array.isArray(words) ? words : []) {
    const folded = normalizeText(word);
    if (!folded) continue;
    if (folded.includes(" ")) phrases.push(folded);
    else singles.add(folded);
  }

  const matches = [];
  for (const token of tokenSet) {
    if (singles.has(token)) matches.push(token);
  }
  const padded = ` ${normalized} `;
  for (const phrase of phrases) {
    if (padded.includes(` ${phrase} `)) matches.push(phrase);
  }
  matches.sort();
  return matches.length ? { state: "matched", matches } : { state: "no-match", matches: [] };
}

// Check the host, path, query and hash of a URL. Percent-encoded text is
// decoded when it is valid UTF-8, so %D0%BF%D0%BE%D1%80%D0%BD%D0%BE matches
// "порно". An invalid URL is "unknown", not "safe".
export function urlSignal(url, words = TEXT_KEYWORDS) {
  if (typeof url !== "string" || !url.trim()) {
    return { state: "unknown", reason: "invalid-url", matches: [] };
  }
  let parsed;
  try {
    parsed = new URL(url);
  } catch (err) {
    return { state: "unknown", reason: "invalid-url", matches: [] };
  }
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    return { state: "unknown", reason: "unsupported-url", matches: [] };
  }
  const decode = (text) => {
    try {
      return decodeURIComponent(text);
    } catch (err) {
      return text;
    }
  };
  const host = parsed.hostname.replace(/^www\./, "");
  const text = [
    host,
    decode(parsed.pathname),
    decode(parsed.search),
    decode(parsed.hash),
  ].join(" ");
  return keywordMatch(text, words);
}

// A custom keyword entry shape:
// { id, text, enabled, scopes: ["url"|"title"|"visible_text"], matchMode: "exact_phrase"|"any_word" }
//
// Matching helpers for custom keywords. They reuse normalizeText and never
// store or return matched text.

export function normalizeCustomKeywordText(value) {
  return normalizeText(value);
}

export const MAX_KEYWORD_LENGTH = 120;
export const MAX_KEYWORD_ENTRIES = 200;
export const KEYWORD_SCOPES = ["url", "title", "visible_text"];

export function validCustomKeywordText(value) {
  if (typeof value !== "string") return false;
  const trimmed = value.trim();
  if (!trimmed) return false;
  if (trimmed.length > MAX_KEYWORD_LENGTH) return false;
  return normalizeText(trimmed).length > 0;
}

// Shared add/edit validation for the dashboard and settings data layer.
export function validateCustomKeywordText(value, options = {}) {
  const raw = typeof value === "string" ? value : "";
  const trimmed = raw.trim();
  if (!trimmed) return { ok: false, text: "", error: "Enter a keyword." };
  if (raw.length > MAX_KEYWORD_LENGTH || trimmed.length > MAX_KEYWORD_LENGTH) {
    return { ok: false, text: "", error: `Keyword must be ${MAX_KEYWORD_LENGTH} characters or fewer. Text was not truncated.` };
  }
  if (!normalizeText(trimmed)) return { ok: false, text: "", error: "Keyword must contain letters or numbers." };
  const ignoreId = options.ignoreId || null;
  const normalized = normalizeText(trimmed);
  const existing = Array.isArray(options.existing) ? options.existing : [];
  const duplicate = existing.some((entry) => {
    if (!entry || typeof entry !== "object") return false;
    if (ignoreId && entry.id === ignoreId) return false;
    return normalizeText(String(entry.text || "")) === normalized;
  });
  if (duplicate) return { ok: false, text: "", error: "This keyword already exists." };
  return { ok: true, text: trimmed, error: "" };
}

// Full-list validator used by the shared settings layer and backup restore.
export function validateCustomKeywordsList(list) {
  const errors = [];
  if (!Array.isArray(list)) return { ok: false, errors: ["customKeywords must be an array."] };
  if (list.length > MAX_KEYWORD_ENTRIES) {
    errors.push(`customKeywords exceeds the ${MAX_KEYWORD_ENTRIES}-entry limit.`);
  }
  const seenText = new Map();
  const seenIds = new Set();
  list.forEach((entry, index) => {
    if (!entry || typeof entry !== "object" || Array.isArray(entry)) {
      errors.push(`Invalid keyword entry at position ${index + 1}.`);
      return;
    }
    if (typeof entry.id !== "string" || !entry.id) errors.push(`Keyword entry at position ${index + 1} needs an id.`);
    else if (seenIds.has(entry.id)) errors.push(`Duplicate keyword id: ${entry.id}`);
    else seenIds.add(entry.id);
    const checked = validateCustomKeywordText(entry.text, { existing: [] });
    if (!checked.ok) errors.push(`Keyword at position ${index + 1}: ${checked.error}`);
    else {
      const key = normalizeText(checked.text);
      if (seenText.has(key)) errors.push(`Duplicate keyword text: ${checked.text} (positions ${seenText.get(key)} and ${index + 1}).`);
      else seenText.set(key, index + 1);
    }
    if (typeof entry.enabled !== "boolean") errors.push(`Keyword at position ${index + 1}: enabled must be boolean.`);
    const scopes = Array.isArray(entry.scopes) ? entry.scopes : [];
    if (!scopes.length || scopes.some((scope) => !KEYWORD_SCOPES.includes(scope))) {
      errors.push(`Keyword at position ${index + 1}: select at least one valid scope.`);
    }
    if (entry.matchMode !== "exact_phrase" && entry.matchMode !== "any_word") {
      errors.push(`Keyword at position ${index + 1}: invalid match mode.`);
    }
  });
  return { ok: errors.length === 0, errors };
}

export function matchCustomKeyword(value, entry) {
  if (!entry || entry.enabled === false) return false;
  if (!entry.text) return false;
  const text = normalizeText(value);
  if (!text) return false;
  const needle = normalizeText(entry.text);
  if (!needle) return false;
  const mode = entry.matchMode === "any_word" ? "any_word" : "exact_phrase";
  if (mode === "exact_phrase") {
    const padded = ` ${text} `;
    return padded.includes(` ${needle} `);
  }
  const textTokens = new Set(text.split(" "));
  return needle.split(" ").some((token) => textTokens.has(token));
}

export function customKeywordsMatch(value, entries, scope) {
  const hits = [];
  if (!Array.isArray(entries)) return hits;
  for (const entry of entries) {
    if (!entry || entry.enabled === false) continue;
    if (scope && Array.isArray(entry.scopes) && !entry.scopes.includes(scope)) continue;
    if (matchCustomKeyword(value, entry)) hits.push(entry);
  }
  return hits;
}

// ASCII single tokens from custom keyword entries with URL scope. Used for DNR.
export function customUrlAsciiKeywords(entries) {
  const words = [];
  if (!Array.isArray(entries)) return words;
  for (const entry of entries) {
    if (!entry || entry.enabled === false) continue;
    if (Array.isArray(entry.scopes) && !entry.scopes.includes("url")) continue;
    words.push(entry.text);
  }
  // Cap to keep the compiled regex under browser memory limits.
  return asciiKeywords(words).slice(0, 40);
}

// Words that are safe to put in the browser DNR regex: normalized, single
// ASCII tokens, no duplicates.
export function asciiKeywords(words) {
  const seen = new Set();
  const out = [];
  for (const word of Array.isArray(words) ? words : []) {
    const folded = normalizeText(String(word));
    if (!folded || folded.includes(" ") || !/^[a-z0-9]+$/.test(folded)) continue;
    if (seen.has(folded)) continue;
    seen.add(folded);
    out.push(folded);
  }
  return out;
}
