// Shared commitment policy for every settings mutation.
// Pure functions only, so the dashboard, the legacy settings page and the
// regression tests apply the same timer-lock and Long Sentence rules.

import {
  CONFIRM_SENTENCE,
  DEFAULTS,
  isLocked,
  lockMinutesLeft,
} from "./settings.js";

// A timer lock blocks every settings key listed here. Read-only access is not
// affected, and writes to keys outside this list are not treated as protected.
export const PROTECTED_MUTATION_KEYS = [
  "enabled",
  "blockAdult",
  "safeSearch",
  "shorts",
  "shortsPlatforms",
  "categories",
  "customBlock",
  "allowList",
  "customKeywords",
  "sensitivity",
  "mode",
  "revealSuggestive",
  "quotes",
];

const PROTECTED_SET = new Set(PROTECTED_MUTATION_KEYS);
const SENSITIVITY_RANK = { low: 0, medium: 1, high: 2 };

function entryHost(entry) {
  if (entry && typeof entry === "object" && !Array.isArray(entry)) {
    return String(entry.hostname || entry.domain || entry.host || "").toLowerCase();
  }
  return String(entry || "").toLowerCase();
}

function entryEnabled(entry) {
  return entry && typeof entry === "object" ? entry.enabled !== false : true;
}

function entrySubdomains(entry) {
  return entry && typeof entry === "object" ? entry.includeSubdomains !== false : true;
}

function siteMap(list) {
  const map = new Map();
  for (const entry of Array.isArray(list) ? list : []) {
    const host = entryHost(entry);
    if (host) map.set(host, entry);
  }
  return map;
}

function keywordMap(list) {
  const map = new Map();
  for (const entry of Array.isArray(list) ? list : []) {
    if (entry && typeof entry === "object" && entry.id) map.set(entry.id, entry);
  }
  return map;
}

function blockListWeakens(previous, next) {
  const before = siteMap(previous);
  const after = siteMap(next);
  for (const [host, entry] of before) {
    if (!entryEnabled(entry)) continue;
    const replacement = after.get(host);
    if (!replacement) return true;
    if (!entryEnabled(replacement)) return true;
    if (entrySubdomains(entry) && !entrySubdomains(replacement)) return true;
  }
  return false;
}

function allowListWeakens(previous, next) {
  const before = siteMap(previous);
  const after = siteMap(next);
  for (const [host, entry] of after) {
    if (!entryEnabled(entry)) continue;
    const old = before.get(host);
    if (!old) return true;
    if (!entryEnabled(old)) return true;
    if (!entrySubdomains(old) && entrySubdomains(entry)) return true;
  }
  return false;
}

function keywordsWeaken(previous, next) {
  const before = keywordMap(previous);
  const after = keywordMap(next);
  for (const [id, entry] of before) {
    if (entry.enabled === false) continue;
    const replacement = after.get(id);
    if (!replacement) return true;
    if (replacement.enabled === false) return true;
    if (String(replacement.text || "").trim() !== String(entry.text || "").trim()) return true;
    const oldScopes = Array.isArray(entry.scopes) ? entry.scopes : [];
    const newScopes = Array.isArray(replacement.scopes) ? replacement.scopes : [];
    if (oldScopes.some((scope) => !newScopes.includes(scope))) return true;
    if (entry.matchMode !== "any_word" && replacement.matchMode === "any_word") return true;
  }
  return false;
}

function categoriesWeaken(previous, next) {
  const old = { ...(previous || {}) };
  const merged = { ...old, ...(next || {}) };
  for (const name of Object.keys(merged)) {
    if (old[name] === true && merged[name] === false) return true;
  }
  return false;
}

function shortsPlatformsWeaken(previous, next) {
  const old = { ...DEFAULTS.shortsPlatforms, ...(previous || {}) };
  const merged = { ...old, ...(next || {}) };
  for (const id of Object.keys(merged)) {
    if (old[id] !== false && merged[id] === false) return true;
  }
  return false;
}

function singleKeyWeakens(previous, key, value) {
  if (key === "enabled" || key === "blockAdult" || key === "safeSearch" || key === "shorts") {
    return previous[key] !== false && value === false;
  }
  if (key === "revealSuggestive") return previous.revealSuggestive === false && value === true;
  if (key === "sensitivity") {
    const oldRank = SENSITIVITY_RANK[previous.sensitivity] ?? 1;
    const newRank = SENSITIVITY_RANK[value] ?? 1;
    return newRank < oldRank;
  }
  if (key === "mode") return previous.mode === "hide" && value === "blur";
  return false;
}

// True when applying `patch` removes or relaxes protection.
export function patchWeakensProtection(previous, patch) {
  if (!patch || typeof patch !== "object") return false;
  if ("categories" in patch && categoriesWeaken(previous.categories, patch.categories)) return true;
  if ("shortsPlatforms" in patch && shortsPlatformsWeaken(previous.shortsPlatforms, patch.shortsPlatforms)) return true;
  if ("customBlock" in patch && blockListWeakens(previous.customBlock, patch.customBlock)) return true;
  if ("allowList" in patch && allowListWeakens(previous.allowList, patch.allowList)) return true;
  if ("customKeywords" in patch && keywordsWeaken(previous.customKeywords, patch.customKeywords)) return true;
  for (const key of Object.keys(patch)) {
    if (!PROTECTED_SET.has(key)) continue;
    if (["categories", "shortsPlatforms", "customBlock", "allowList", "customKeywords"].includes(key)) continue;
    if (singleKeyWeakens(previous, key, patch[key])) return true;
  }
  return false;
}

export function isProtectedPatch(patch) {
  if (!patch || typeof patch !== "object") return false;
  return Object.keys(patch).some((key) => PROTECTED_SET.has(key));
}

export function confirmationMatches(value) {
  return String(value == null ? "" : value).trim() === CONFIRM_SENTENCE;
}

// Decide whether a settings write may continue.
// Return: { allowed, code, message, requiresConfirmation, weakening }
export function authorizeMutation(settings, patch, options = {}) {
  const current = settings || {};
  const protectedPatch = isProtectedPatch(patch);
  const weakening = patchWeakensProtection(current, patch);
  if (!protectedPatch) {
    return { allowed: true, code: "allowed", message: "", requiresConfirmation: false, weakening: false };
  }
  if (isLocked(current)) {
    const minutes = lockMinutesLeft(current);
    return {
      allowed: false,
      code: "timer-lock",
      message: `Settings are locked for ${minutes} more minute(s). This protected change was not saved.`,
      requiresConfirmation: false,
      weakening,
    };
  }
  if (weakening && current.longSentence === true) {
    if (confirmationMatches(options.confirmationText)) {
      return { allowed: true, code: "allowed", message: "", requiresConfirmation: false, weakening };
    }
    return {
      allowed: false,
      code: "long-sentence",
      message: `Long Sentence protection is on. Type "${CONFIRM_SENTENCE}" to confirm this change that weakens protection.`,
      requiresConfirmation: true,
      weakening,
    };
  }
  return { allowed: true, code: "allowed", message: "", requiresConfirmation: false, weakening };
}
