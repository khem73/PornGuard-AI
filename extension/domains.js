// PornGuard AI domain rules: pure functions only, no browser API.
//
// One place for domain cleanup, matching, source merging and remote update
// validation. A domain is never called "safe" here: the best answer for a
// domain that matches no list is "unknown".

import { URL_KEYWORDS, urlSignal } from "./keywords.js";

// Lower case, strip a scheme, path, port, wildcard prefix, leading dots and
// "www.", and validate the label shape. Empty string means invalid.
export function normalizeDomain(value) {
  let text = String(value == null ? "" : value).trim().toLowerCase();
  if (!text) return "";
  text = text.replace(/^[a-z][a-z0-9+.-]*:\/\//, "");
  text = text.replace(/^[^@/]*@/, "");
  text = text.split(/[/?#\\]/)[0];
  text = text.replace(/:\d+$/, "");
  text = text.replace(/^\*?\.+/, "").replace(/\.+$/, "");
  if (text.startsWith("www.") && text.split(".").length > 2) text = text.slice(4);
  if (!text || text.length > 253) return "";
  if (!/^[a-z0-9-]+(\.[a-z0-9-]+)+$/.test(text)) return "";
  return text;
}

export function cleanDomainList(list, limit = 20000) {
  const seen = new Set();
  const out = [];
  for (const item of Array.isArray(list) ? list : []) {
    const text = normalizeDomain(item);
    if (!text || seen.has(text)) continue;
    seen.add(text);
    out.push(text);
    if (out.length >= limit) break;
  }
  return out;
}

// True when host is the domain itself or a subdomain of it. Both sides are
// normalized first, so "WWW.Example.com." matches "example.com".
export function domainMatches(host, domain) {
  const h = normalizeDomain(host);
  const d = normalizeDomain(domain);
  if (!h || !d) return false;
  return h === d || h.endsWith(`.${d}`);
}

export function hostInList(host, list) {
  return (Array.isArray(list) ? list : []).some((domain) => domainMatches(host, domain));
}

// Merge several source lists in priority order (first list wins position) and
// remove duplicates after normalization.
export function mergeDomainLists(...lists) {
  const seen = new Set();
  const out = [];
  for (const list of lists) {
    for (const domain of cleanDomainList(list, 50000)) {
      if (seen.has(domain)) continue;
      seen.add(domain);
      out.push(domain);
    }
  }
  return out;
}

// Decide the state of one URL or host. The possible states are "allowed",
// "blocked" or "unknown"; there is no "safe" state.
export function classifyHost(
  host,
  { allowList = [], customBlock = [], adultDomains = [], href = "" } = {}
) {
  const cleanHost = normalizeDomain(host);
  if (!cleanHost) {
    return { state: "unknown", reason: "invalid-host", matched: "" };
  }
  if (hostInList(cleanHost, allowList)) {
    return { state: "allowed", reason: "allow-list", matched: cleanHost };
  }
  if (hostInList(cleanHost, customBlock)) {
    return { state: "blocked", reason: "custom-block", matched: cleanHost };
  }
  if (hostInList(cleanHost, adultDomains)) {
    return { state: "blocked", reason: "adult-list", matched: cleanHost };
  }
  const signal = urlSignal(href || `https://${cleanHost}`, URL_KEYWORDS);
  if (signal.state === "matched") {
    return { state: "blocked", reason: "keyword", matched: signal.matches[0] };
  }
  return { state: "unknown", reason: "not-on-list", matched: "" };
}

// Validate a remote list update before it replaces the stored list.
// Rules:
//   - the answer must be a list or {domains: [...]}
//   - at least `min` valid domains must remain
//   - fewer than half of the lines may be invalid
//   - a list must not fall below half its previous size when the old list was
//     at least twice `min` (keeps a broken download from wiping the list)
export function validateRemoteUpdate(raw, { max = 20000, min = 50, previous = [] } = {}) {
  const input = Array.isArray(raw)
    ? raw
    : raw && typeof raw === "object" && Array.isArray(raw.domains)
      ? raw.domains
      : null;
  if (!input) return { ok: false, reason: "not-a-list", domains: [] };
  // Check quality on the full cleaned list, then apply the size cap. Otherwise
  // a valid list that is only cut to `max` would look full of bad lines.
  const all = cleanDomainList(input, 50000);
  const domains = all.slice(0, max);
  if (all.length === 0) return { ok: false, reason: "too-small", domains: [] };
  if (all.length < min) return { ok: false, reason: "too-small", domains: [] };
  if (input.length > 0 && all.length * 2 < input.length) {
    return { ok: false, reason: "too-many-invalid", domains: [] };
  }
  const old = cleanDomainList(previous, max);
  if (old.length >= min * 2 && all.length * 2 < old.length) {
    return { ok: false, reason: "sudden-shrink", domains: [] };
  }
  return { ok: true, reason: "ok", domains };
}
