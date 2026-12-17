// PornGuard AI bulk list import helpers. Pure functions only.

import { normalizeDomain, isPublicSuffix } from "./domains.js";

function suffixCandidate(line) {
  let text = String(line == null ? "" : line).trim().toLowerCase();
  text = text.replace(/^[a-z][a-z0-9+.-]*:\/\//, "");
  text = text.split(/[/?#\\\\]/)[0];
  text = text.replace(/:\d+$/, "");
  return text;
}

// Parse pasted text into valid, duplicate, already-present and invalid entries.
// `existing` is the current list (array of domains).
export function parseBulkText(text, isAllow, existing) {
  const lines = String(text || "").split(/\r?\n/);
  const total = lines.length;
  const valid = [];
  const seen = new Set();
  const invalid = [];
  const duplicates = [];
  const existingSet = new Set(existing || []);
  const already = [];
  let publicSuffixRejects = 0;
  for (const raw of lines) {
    const line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    const host = normalizeDomain(line);
    const candidate = suffixCandidate(line);
    const suffix = isPublicSuffix(host) || (host === "" && candidate.includes(".") && isPublicSuffix(candidate));
    if (!host || suffix) {
      if (suffix) publicSuffixRejects += 1;
      invalid.push(line);
      continue;
    }
    if (seen.has(host)) { duplicates.push(host); continue; }
    seen.add(host);
    if (existingSet.has(host)) already.push(host);
    else valid.push(host);
  }
  return { total, valid, invalid, duplicates, already, publicSuffixRejects };
}