// PornGuard AI domain rules: pure functions only, no browser API.
//
// One place for domain cleanup, matching, source merging and remote update
// validation. A domain is never called "safe" here: the best answer for a
// domain that matches no list is "unknown".

import { URL_KEYWORDS, urlSignal } from "./keywords.js";
import { PSL_RULES, PSL_SOURCE } from "./psl_data.js";

export { PSL_SOURCE };

// The Public Suffix List snapshot is pinned in vendor/public_suffix_list/ and
// encoded by tools/update_psl_data.py. Rules keep normal, wildcard (*.) and
// exception (!) forms. ICANN and PRIVATE sections are both included, because
// a private suffix such as github.io or blogspot.com must not let one tenant
// allow every other tenant.
let pslCache = null;

function pslSets() {
  if (pslCache) return pslCache;
  const normal = new Set();
  const wildcard = new Set();
  const exception = new Set();
  for (const line of String(PSL_RULES).split("\n")) {
    const rule = line.trim().toLowerCase();
    if (!rule) continue;
    if (rule.startsWith("!")) exception.add(rule.slice(1));
    else if (rule.startsWith("*.")) wildcard.add(rule.slice(2));
    else normal.add(rule);
  }
  pslCache = { normal, wildcard, exception };
  return pslCache;
}

// Convert a host name to lower-case ASCII (punycode) labels. An invalid name
// returns an empty string and is never guessed as safe.
function toAsciiDomain(text) {
  let value = String(text == null ? "" : text).trim().toLowerCase();
  value = value.replace(/^\.+|\.+$/g, "");
  if (!value) return "";
  if (/[^\x00-\x7f]/.test(value)) {
    try {
      value = new URL(`http://${value}`).hostname.toLowerCase();
    } catch (err) {
      return "";
    }
  }
  return value.replace(/\.+$/, "");
}

// The public suffix of an ASCII domain name, using the prevailing rule:
// exception rules override normal and wildcard rules; otherwise the longest
// matching rule wins; a single unknown label falls back to the implicit "*"
// rule (the last label). This is the standard Public Suffix List algorithm.
function publicSuffixOf(asciiDomain) {
  const labels = asciiDomain.split(".");
  if (labels.length === 0 || !labels[0]) return "";
  const sets = pslSets();

  // Exception rules: the public suffix is the exception rule minus its
  // leftmost label. Exception rules win over wildcard and normal rules.
  for (let i = 0; i < labels.length; i += 1) {
    const candidate = labels.slice(i).join(".");
    if (sets.exception.has(candidate)) {
      return candidate.split(".").slice(1).join(".");
    }
  }

  let best = "";
  let bestCount = 0;
  const consider = (suffix) => {
    if (!suffix) return;
    const count = suffix.split(".").length;
    if (count > bestCount) {
      best = suffix;
      bestCount = count;
    }
  };

  for (let i = 0; i < labels.length; i += 1) {
    const candidate = labels.slice(i).join(".");
    if (sets.normal.has(candidate)) consider(candidate);
  }
  for (const base of sets.wildcard) {
    const baseLabels = base.split(".");
    const need = baseLabels.length + 1;
    if (labels.length < need) continue;
    const tail = labels.slice(labels.length - baseLabels.length).join(".");
    if (tail === base) consider(labels.slice(labels.length - need).join("."));
  }
  if (best) return best;
  return labels[labels.length - 1];
}

// True when the name is a public suffix on its own, for example "co.uk",
// "foo.ck" (matched by *.ck), "blogspot.com" or "com". It is not a website
// that can be put on a list.
export function isPublicSuffix(value) {
  const text = toAsciiDomain(value);
  if (!text) return false;
  const labels = text.split(".");
  if (labels.length === 1) return true;
  return publicSuffixOf(text) === text;
}

// Validate the ASCII label shape, label length, total length and public-suffix
// boundary. Empty string means invalid.
function validDomain(text) {
  if (!text || text.length > 253) return "";
  const labels = text.split(".");
  if (labels.length < 2) return "";
  for (const label of labels) {
    if (!label || label.length > 63) return "";
    if (!/^[a-z0-9-]+$/.test(label)) return "";
    if (label.startsWith("-") || label.endsWith("-")) return "";
  }
  const suffix = publicSuffixOf(text);
  if (!suffix || suffix === text) return "";
  return text;
}

// Lower case, strip a scheme, path, port, wildcard prefix, leading dots and a
// leading "www.", strip a trailing dot, convert internationalised names to
// punycode, and validate the label shape. "www." is removed only when the rest
// is a valid registrable domain, so "www.co.uk" stays "www.co.uk" instead of
// becoming the public suffix "co.uk".
export function normalizeDomain(value) {
  let text = String(value == null ? "" : value).trim().toLowerCase();
  if (!text) return "";
  text = text.replace(/^[a-z][a-z0-9+.-]*:\/\//, "");
  text = text.replace(/^[^@/]*@/, "");
  text = text.split(/[/?#\\]/)[0];
  text = text.replace(/:\d+$/, "");
  text = text.replace(/^\*?\.+/, "").replace(/\.+$/, "");
  text = toAsciiDomain(text);
  if (!text) return "";
  if (text.startsWith("www.")) {
    const withoutWww = validDomain(text.slice(4));
    if (withoutWww) text = withoutWww;
  }
  return validDomain(text);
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

// True when host matches one user website entry (object or legacy string),
// respecting its enabled state and exact-host vs subdomain scope.
export function websiteEntryMatches(entry, host) {
  if (!websiteEntryEnabled(entry)) return false;
  const h = normalizeDomain(host);
  const a = websiteEntryHostname(entry);
  if (!h || !a) return false;
  if (websiteEntryIncludesSubdomains(entry)) {
    return h === a || h.endsWith(`.${a}`);
  }
  return h === a;
}

function listMatchesHost(list, host) {
  return (Array.isArray(list) ? list : []).some((entry) => websiteEntryMatches(entry, host));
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
  if (listMatchesHost(allowList, cleanHost)) {
    return { state: "allowed", reason: "allow-list", matched: cleanHost };
  }
  if (listMatchesHost(customBlock, cleanHost)) {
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

// Helpers for website entries that may be stored as either a plain domain
// string (legacy format) or a per-entry object with id, hostname, enabled,
// includeSubdomains and createdAt. Every helper accepts both forms so old
// settings keep working.
export function websiteEntryHostname(value) {
  if (value && typeof value === "object" && !Array.isArray(value)) {
    return normalizeDomain(value.hostname ?? value.domain ?? value.host ?? "");
  }
  return normalizeDomain(value);
}

export function websiteEntryEnabled(value) {
  if (value && typeof value === "object" && !Array.isArray(value)) {
    return value.enabled !== false;
  }
  return true;
}

export function websiteEntryIncludesSubdomains(value) {
  if (value && typeof value === "object" && !Array.isArray(value)) {
    return value.includeSubdomains !== false;
  }
  return true;
}

export function websiteEntryId(value, fallback = "") {
  if (value && typeof value === "object" && !Array.isArray(value) && typeof value.id === "string" && value.id) {
    return value.id;
  }
  return fallback;
}

// Convert a mixed list of strings/objects into a clean list of hostname
// strings (enabled entries only), preserving order and de-duplicating.
export function cleanWebsiteHostnames(list) {
  const seen = new Set();
  const out = [];
  for (const item of Array.isArray(list) ? list : []) {
    if (!websiteEntryEnabled(item)) continue;
    const host = websiteEntryHostname(item);
    if (!host || seen.has(host)) continue;
    seen.add(host);
    out.push(host);
  }
  return out;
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
