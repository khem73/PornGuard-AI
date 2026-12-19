// Website list export/import helpers. Pure functions only.
//
// Plain host lines keep full compatibility with older string-based lists:
// "example.com" means host plus subdomains, enabled.
// Optional markers preserve migrated object entries:
//   =example.com  exact host only
//   !example.com  disabled, host plus subdomains
//   !=example.com disabled, exact host only

import { normalizeDomain, isPublicSuffix } from "./domains.js";

export const SITE_EXPORT_FORMAT = "pornguard-site-list-v2";

function hostnameOf(entry) {
  if (entry && typeof entry === "object" && !Array.isArray(entry)) {
    return normalizeDomain(entry.hostname ?? entry.domain ?? entry.host ?? "");
  }
  return normalizeDomain(entry);
}

export function serializeSiteList(entries) {
  const lines = [];
  for (const entry of Array.isArray(entries) ? entries : []) {
    const host = hostnameOf(entry);
    if (!host) continue;
    const object = entry && typeof entry === "object" && !Array.isArray(entry);
    const disabled = object && entry.enabled === false;
    const exact = object && entry.includeSubdomains === false;
    lines.push(`${disabled ? "!" : ""}${exact ? "=" : ""}${host}`);
  }
  return lines.length ? `${lines.join("\n")}\n` : "";
}

// Parse exported text into website entry objects. Legacy plain-host lines
// become enabled host-plus-subdomains entries. Returns invalid lines separately.
export function parseSiteListText(text, options = {}) {
  const isAllow = Boolean(options.isAllow);
  const entries = [];
  const invalid = [];
  const duplicates = [];
  const seen = new Set();
  for (const raw of String(text || "").split(/\r?\n/)) {
    let line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    let disabled = false;
    let exact = false;
    if (line.startsWith("!")) {
      disabled = true;
      line = line.slice(1).trim();
    }
    if (line.startsWith("=")) {
      exact = true;
      line = line.slice(1).trim();
    }
    const host = normalizeDomain(line);
    if (!host || (isAllow && isPublicSuffix(host))) {
      invalid.push(raw.trim());
      continue;
    }
    if (seen.has(host)) {
      duplicates.push(host);
      continue;
    }
    seen.add(host);
    entries.push({
      hostname: host,
      enabled: !disabled,
      includeSubdomains: !exact,
    });
  }
  return { entries, invalid, duplicates };
}
