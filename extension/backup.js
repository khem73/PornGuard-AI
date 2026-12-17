// PornGuard AI settings backup helpers. Pure validation only: no browser API.
//
// The schema is versioned JSON. Restore validates every setting before
// applying it, and rejects anything outside the approved key set.

import { DEFAULTS } from "./settings.js";
import { normalizeDomain, isPublicSuffix } from "./domains.js";

export const BACKUP_SCHEMA_VERSION = 1;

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
  if (obj.schemaVersion !== BACKUP_SCHEMA_VERSION) {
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
    if (Array.isArray(def)) {
      if (!Array.isArray(val)) { errors.push(`${key} must be an array.`); continue; }
      const cleaned = [];
      for (const item of val) {
        const host = normalizeDomain(item);
        if (!host) { errors.push(`Invalid domain in ${key}: ${item}`); continue; }
        if (key === "allowList" && isPublicSuffix(host)) { errors.push(`Public suffix not allowed in allowList: ${host}`); continue; }
        if (!cleaned.includes(host)) cleaned.push(host);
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