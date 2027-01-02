// PornGuard AI settings backup helpers. Pure validation only: no browser API.
//
// The schema is versioned JSON. Restore validates every setting before
// applying it, and rejects anything outside the approved key set.

import { DEFAULTS } from "./settings.js";
import { normalizeDomain, isPublicSuffix } from "./domains.js";
import { MAX_KEYWORD_LENGTH, MAX_KEYWORD_ENTRIES, normalizeText } from "./keywords.js";

export const BACKUP_SCHEMA_VERSION = 2;
export const SUPPORTED_BACKUP_VERSIONS = [1, 2];

export function approvedKeys() {
  return Object.keys(DEFAULTS);
}

// Validate a parsed backup object. Returns { ok, errors, settings }.
// `settings` is null when validation fails.
export function validateBackup(obj) {
  const errors = [];
  if (!obj || typeof obj !== "object" || Array.isArray(obj)) {
    return { ok: false, errors: ["Backup must be a JSON object."], settings: null };
  }
  if (!SUPPORTED_BACKUP_VERSIONS.includes(obj.schemaVersion)) {
    errors.push(`Unsupported schema version: ${obj.schemaVersion}`);
  }
  if (!obj.settings || typeof obj.settings !== "object" || Array.isArray(obj.settings)) {
    errors.push("Missing or invalid settings object.");
    return { ok: false, errors, settings: null };
  }
  const incoming = obj.settings;
  const unknown = Object.keys(incoming).filter((k) => !approvedKeys().includes(k));
  if (unknown.length) errors.push(`Unknown fields: ${unknown.join(", ")}`);

  const next = {};
  for (const key of approvedKeys()) {
    if (incoming[key] === undefined) { next[key] = DEFAULTS[key]; continue; }
    const val = incoming[key];
    const def = DEFAULTS[key];
    if (key === "shortsPlatforms") {
      if (!val || typeof val !== "object" || Array.isArray(val)) {
        errors.push(`${key} must be an object.`);
        continue;
      }
      const known = Object.keys(def);
      const unknown = Object.keys(val).filter((id) => !known.includes(id));
      if (unknown.length) errors.push(`Unknown Shorts/Reels platform: ${unknown.join(", ")}`);
      const clean = { ...def };
      for (const id of known) {
        if (val[id] === undefined) continue;
        if (typeof val[id] !== "boolean") {
          errors.push(`${key}.${id} must be boolean.`);
          continue;
        }
        clean[id] = val[id];
      }
      next[key] = clean;
      continue;
    }
    if (key === "customKeywords") {
      if (!Array.isArray(val)) { errors.push(`${key} must be an array.`); continue; }
      const cleaned = [];
      const seen = new Set();
      const seenText = new Set();
      for (const item of val) {
        if (!item || typeof item !== "object" || Array.isArray(item)) {
          errors.push(`Invalid keyword entry in ${key}.`);
          continue;
        }
        const rawText = typeof item.text === "string" ? item.text : "";
        const text = rawText.trim();
        if (!text || rawText.length > MAX_KEYWORD_LENGTH || text.length > MAX_KEYWORD_LENGTH) { errors.push(`Invalid keyword text in ${key}: ${item.text}`); continue; }
        const normalized = normalizeText(text);
        if (seenText.has(normalized)) { errors.push(`Duplicate keyword in ${key}: ${text}`); continue; }
        seenText.add(normalized);
        if (typeof item.enabled !== "boolean") { errors.push(`Invalid enabled value in ${key}.`); continue; }
        const scopes = Array.isArray(item.scopes) ? item.scopes.filter((s) => ["url", "title", "visible_text"].includes(s)) : [];
        if (!scopes.length) { errors.push(`Missing scope in ${key}.`); continue; }
        const matchMode = item.matchMode === "any_word" ? "any_word" : "exact_phrase";
        const id = typeof item.id === "string" && item.id ? item.id : `kw-${cleaned.length + 1}`;
        if (seen.has(id)) continue;
        seen.add(id);
        cleaned.push({ id, text, enabled: item.enabled, scopes, matchMode });
      }
      if (val.length > MAX_KEYWORD_ENTRIES || cleaned.length > MAX_KEYWORD_ENTRIES) { errors.push(`${key} exceeds the ${MAX_KEYWORD_ENTRIES}-entry limit.`); continue; }
      next[key] = cleaned;
      continue;
    }
    if (Array.isArray(def)) {
      if (!Array.isArray(val)) { errors.push(`${key} must be an array.`); continue; }
      const cleaned = [];
      const seenIds = new Set();
      for (const item of val) {
        let host = "";
        let enabled = true;
        let includeSubdomains = true;
        let id = "";
        if (item && typeof item === "object" && !Array.isArray(item)) {
          host = normalizeDomain(item.hostname ?? item.domain ?? item.host ?? "");
          if (typeof item.enabled === "boolean") enabled = item.enabled;
          if (typeof item.includeSubdomains === "boolean") includeSubdomains = item.includeSubdomains;
          if (typeof item.id === "string" && item.id) id = item.id;
        } else {
          host = normalizeDomain(item);
        }
        if (!host) { errors.push(`Invalid domain in ${key}: ${item}`); continue; }
        if (key === "allowList" && isPublicSuffix(host)) { errors.push(`Public suffix not allowed in allowList: ${host}`); continue; }
        // De-duplicate by hostname.
        if (cleaned.some((e) => (typeof e === "string" ? e : e.hostname) === host)) continue;
        const entry = (item && typeof item === "object" && !Array.isArray(item))
          ? { id: id || `web-${cleaned.length + 1}`, hostname: host, enabled, includeSubdomains, createdAt: Number(item.createdAt) || Date.now() }
          : host;
        // Preserve legacy string format only when input was strings.
        cleaned.push(entry);
        if (id) seenIds.add(id);
      }
      // The 200-entry cap is a deliberate product limit. Restore must not
      // bypass it, even through a hand-edited backup file.
      if ((key === "customBlock" || key === "allowList") && cleaned.length > 200) {
        errors.push(`${key} exceeds the 200-entry limit.`);
        continue;
      }
      next[key] = cleaned;
    } else if (def && typeof def === "object" && !Array.isArray(def)) {
      if (!val || typeof val !== "object" || Array.isArray(val)) { errors.push(`${key} must be an object.`); continue; }
      next[key] = { ...def, ...val };
    } else if (typeof def === "boolean") {
      if (typeof val !== "boolean") { errors.push(`${key} must be boolean.`); continue; }
      next[key] = val;
    } else if (typeof def === "number") {
      if (typeof val !== "number" || !Number.isFinite(val)) { errors.push(`${key} must be a number.`); continue; }
      next[key] = val;
    } else {
      if (typeof val !== "string") { errors.push(`${key} must be a string.`); continue; }
      next[key] = val;
    }
  }
  if (errors.length) return { ok: false, errors, settings: null };
  return { ok: true, errors: [], settings: next };
}

// Import only the website and keyword rules exported by the native Windows app.
// Existing browser preferences (master switch, Shorts, safe search, etc.) are
// preserved. The same strict validators used by full backups validate every
// imported item before it can reach browser storage.
export const WINDOWS_RULES_EXPORT_SCHEMA_VERSION = 1;

export function validateWindowsRulesImport(obj, currentSettings = DEFAULTS) {
  const errors = [];
  const allowedRootKeys = [
    "schemaVersion",
    "source",
    "exportedAt",
    "customBlock",
    "allowList",
    "customKeywords",
  ];

  if (!obj || typeof obj !== "object" || Array.isArray(obj)) {
    return { ok: false, errors: ["Windows rules file must be a JSON object."], settings: null };
  }
  if (obj.schemaVersion !== WINDOWS_RULES_EXPORT_SCHEMA_VERSION) {
    errors.push("Unsupported Windows rules schema version.");
  }
  if (obj.source !== "PornGuardAI.Windows") {
    errors.push("File was not exported by PornGuard AI for Windows.");
  }
  const unknown = Object.keys(obj).filter((key) => !allowedRootKeys.includes(key));
  if (unknown.length) errors.push("Unknown fields: " + unknown.join(", "));
  if (obj.exportedAt !== undefined && (typeof obj.exportedAt !== "string" || !Number.isFinite(Date.parse(obj.exportedAt)))) {
    errors.push("exportedAt must be a valid date string.");
  }
  for (const key of ["customBlock", "allowList", "customKeywords"]) {
    if (!Array.isArray(obj[key])) errors.push(key + " must be an array.");
  }
  if (errors.length) return { ok: false, errors, settings: null };

  const current = currentSettings && typeof currentSettings === "object" && !Array.isArray(currentSettings)
    ? currentSettings
    : DEFAULTS;
  const merged = {};
  for (const key of approvedKeys()) {
    merged[key] = current[key] === undefined ? DEFAULTS[key] : current[key];
  }
  merged.customBlock = obj.customBlock;
  merged.allowList = obj.allowList;
  merged.customKeywords = obj.customKeywords;

  const checked = validateBackup({
    schemaVersion: BACKUP_SCHEMA_VERSION,
    settings: merged,
  });
  return {
    ok: checked.ok,
    errors: checked.errors,
    settings: checked.settings,
  };
}
