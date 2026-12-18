// V028 tokenization. Pure functions, no DOM.
// Tokenization rules are documented here and must stay consistent between
// training and inference.

export const DEFAULT_TOKENIZE_OPTIONS = {
  minTokenLength: 2,
  keepNumbers: true,
  bigrams: false,
  maxTokens: 2000,
};

// A token is a run of Unicode letters or numbers. Everything else is a
// separator. This keeps tokenization deterministic across engines.
const TOKEN_RE = /[\p{L}\p{N}]+/gu;

export function tokenize(text, options) {
  const opts = { ...DEFAULT_TOKENIZE_OPTIONS, ...(options || {}) };
  const s = String(text == null ? "" : text);
  const matches = s.match(TOKEN_RE) || [];
  let tokens = matches.map((t) => t);
  if (!opts.keepNumbers) {
    tokens = tokens.filter((t) => /[^\d]/.test(t));
  }
  if (opts.minTokenLength && opts.minTokenLength > 1) {
    tokens = tokens.filter((t) => t.length >= opts.minTokenLength);
  }
  if (opts.maxTokens && tokens.length > opts.maxTokens) {
    tokens = tokens.slice(0, opts.maxTokens);
  }
  if (opts.bigrams) {
    const bigrams = [];
    for (let i = 0; i + 1 < tokens.length; i++) {
      bigrams.push(tokens[i] + "_" + tokens[i + 1]);
    }
    tokens = tokens.concat(bigrams);
  }
  return tokens;
}

export function splitSentences(text) {
  const s = String(text == null ? "" : text);
  // Simple sentence segmentation on . ! ? followed by space or end.
  const parts = s.split(/(?<=[.!?])\s+/u);
  return parts.map((p) => p.trim()).filter(Boolean);
}

export function countTokens(tokens) {
  const counts = Object.create(null);
  for (const t of tokens || []) {
    counts[t] = (counts[t] || 0) + 1;
  }
  return counts;
}