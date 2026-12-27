// PornGuard AI settings. One place, so every page and the worker agree.
//
// The old keys keep their names: `enabled`, `mode`, `sensitivity` and
// `revealSuggestive`. A user who updates keeps their choice.

import { normalizeDomain, domainMatches, websiteEntryHostname, websiteEntryEnabled, websiteEntryIncludesSubdomains } from "./domains.js";
import { SHORTS_PLATFORM_DEFAULTS, normalizeShortsPlatforms } from "./shorts_settings.js";
import { validateCustomKeywordsList } from "./keywords.js";
import { normalizeModerationSettings, MODERATION_PROFILES_NAMES, SUGGESTIVE_ACTIONS, UNCERTAIN_ACTIONS, MODERATION_PROFILES } from "./moderation_policy.js";

export const DEFAULTS = {
  // Content protection (AI)
  enabled: true,
  mode: "blur",
  sensitivity: "medium",
  revealSuggestive: true,
  // Leave the current tab and show the PornGuard block page after a valid
  // AI-positive result. Supported values: off, explicit_only, explicit_and_suggestive.
  aiSiteExitMode: "explicit_and_suggestive",

  // Feature cards
  blockAdult: true, // adult websites + the AI that finds new ones
  shorts: true, // Shorts / Reels master switch
  shortsPlatforms: { ...SHORTS_PLATFORM_DEFAULTS }, // saved per-platform choices
  safeSearch: true,
  quotes: true,
  customMessage: "",
  redirectUrl: "",

  // Context-aware moderation (Sprint 15)
  moderationProfile: "balanced",
  moderationSuggestiveAction: "blur",
  moderationUncertainAction: "uncertain",
  moderationExplicitThreshold: null,
  moderationSuggestiveThreshold: null,
  moderationLowConfidenceThreshold: null,
  customModerationSuggestiveAction: null,
  customModerationUncertainAction: null,

  // Commitment
  longSentence: false,
  lockUntil: 0,

  // Categories
  categories: { gaming: false, gambling: false, dating: false, social: false },

  // User lists
  customBlock: [],
  allowList: [],

  // Optional HTTPS JSON file with extra adult domains. Empty means the
  // packaged lists only. A bad or refused update keeps the old list.
  remoteBlocklistUrl: "",

  // User-created keyword rules. Each entry: {id, text, enabled, scopes, matchMode}.
  customKeywords: [],

  // Needs the partner service. Kept here so the page can show the state.
  partnerEmail: "",
};

// The user must type this to turn protection off when Long Sentence is on.
export const CONFIRM_SENTENCE = "I choose to protect myself.";

// A switch that turns one of these off is a "protection change".
export const PROTECTED_KEYS = ["enabled", "blockAdult", "shorts", "safeSearch", "categories", "aiSiteExitMode"];

function migrateWebsiteList(list) {
  if (!Array.isArray(list)) return list;
  if (!list.some((item) => typeof item === "string")) return list;
  const out = [];
  const seen = new Set();
  for (const item of list) {
    if (item && typeof item === "object" && !Array.isArray(item)) { out.push(item); continue; }
    const host = normalizeDomain(item);
    if (!host || seen.has(host)) continue;
    seen.add(host);
    out.push({
      id: (typeof crypto !== "undefined" && crypto.randomUUID) ? crypto.randomUUID() : `web-${Date.now()}-${Math.random().toString(36).slice(2)}`,
      hostname: host,
      enabled: true,
      includeSubdomains: true,
      createdAt: Date.now(),
    });
  }
  return out;
}

export async function getSettings() {
  const { settings } = await chrome.storage.local.get("settings");
  const saved = settings || {};
  const merged = normalizeSettings(saved);
  // Migrate legacy string-array website lists to per-entry objects once.
  let migrated = false;
  if (Array.isArray(merged.customBlock) && merged.customBlock.some((x) => typeof x === "string")) {
    merged.customBlock = migrateWebsiteList(merged.customBlock);
    migrated = true;
  }
  if (Array.isArray(merged.allowList) && merged.allowList.some((x) => typeof x === "string")) {
    merged.allowList = migrateWebsiteList(merged.allowList);
    migrated = true;
  }
  if (migrated) {
    // Write the migrated lists straight to storage. Calling saveSettings here
    // would call getSettings again and start a second migration of the same
    // stored strings before the first write finished.
    chrome.storage.local.set({ settings: merged }).catch(() => {});
  }
  return merged;
}

export async function saveSettings(patch) {
  const normalizedPatch = patch && typeof patch === "object" ? { ...patch } : patch;
  if (normalizedPatch && normalizedPatch.protectionProfile !== undefined && normalizedPatch.moderationProfile === undefined) {
    normalizedPatch.moderationProfile = normalizedPatch.protectionProfile;
  }
  if (normalizedPatch && normalizedPatch.profile !== undefined && normalizedPatch.moderationProfile === undefined) {
    normalizedPatch.moderationProfile = normalizedPatch.profile;
  }
  patch = normalizedPatch;
  if (patch && Object.prototype.hasOwnProperty.call(patch, "aiSiteExitMode") &&
      !["off", "explicit_only", "explicit_and_suggestive"].includes(patch.aiSiteExitMode)) {
    throw new Error("Invalid automatic site-exit setting.");
  }
  if (patch && Object.prototype.hasOwnProperty.call(patch, "customKeywords")) {
    const checked = validateCustomKeywordsList(patch.customKeywords);
    if (!checked.ok) throw new Error(checked.errors[0] || "Invalid custom keyword list.");
  }
  // Validate moderation settings. Invalid values must not silently become
  // permissive or excessively restrictive: reject the whole save.
  if (patch && (patch.moderationProfile !== undefined || patch.moderationSuggestiveAction !== undefined || patch.moderationUncertainAction !== undefined || patch.moderationExplicitThreshold !== undefined || patch.moderationSuggestiveThreshold !== undefined || patch.moderationLowConfidenceThreshold !== undefined)) {
    const mod = {
      profile: patch.moderationProfile,
      moderationProfile: patch.moderationProfile,
      suggestiveAction: patch.moderationSuggestiveAction,
      moderationSuggestiveAction: patch.moderationSuggestiveAction,
      uncertainAction: patch.moderationUncertainAction,
      moderationUncertainAction: patch.moderationUncertainAction,
      explicitThreshold: patch.moderationExplicitThreshold,
      suggestiveThreshold: patch.moderationSuggestiveThreshold,
      lowConfidenceThreshold: patch.moderationLowConfidenceThreshold,
    };
    // dynamic import to avoid circular; moderation_policy has no browser deps
    const { validateModerationSettings } = await import("./moderation_policy.js");
    const checked = validateModerationSettings(mod);
    if (!checked.ok) throw new Error(checked.errors[0] || "Invalid moderation settings.");
  }
  const next = { ...(await getSettings()), ...patch };
  await chrome.storage.local.set({ settings: next });
  return next;
}

export function isLocked(settings) {
  return Number(settings.lockUntil) > Date.now();
}

export function lockMinutesLeft(settings) {
  return Math.max(0, Math.ceil((Number(settings.lockUntil) - Date.now()) / 60000));
}

// "https://www.Example.com/x" -> "example.com". Empty string when it is not a
// valid registrable domain name. The shared normalizer keeps public suffixes
// such as "co.uk" out of allow and block lists.
export function cleanDomain(value) {
  return normalizeDomain(value);
}

export function hostAllowed(host, allowList) {
  return (allowList || []).some((d) => {
    if (!websiteEntryEnabled(d)) return false;
    const allowed = websiteEntryHostname(d);
    if (!allowed) return false;
    const h = normalizeDomain(host);
    const a = normalizeDomain(allowed);
    if (!h || !a) return false;
    if (websiteEntryIncludesSubdomains(d)) {
      return h === a || h.endsWith(`.${a}`);
    }
    return h === a;
  });
}

// One place that decides whether protection is fully on, off, or only partly
// working. `engine` is the answer to engineStatus (or null), and `ruleMode` is
// the value saved by the background worker: redirect, block, off or failed.
export function protectionState({ enabled, engine, ruleMode = "off", ruleError = "" } = {}) {
  if (!enabled) {
    return {
      state: "disabled",
      tone: "",
      done: true,
      text: "Protection is off. No sites are blocked and pictures are not checked.",
    };
  }
  if (!engine) {
    return {
      state: "error",
      tone: "bad",
      done: true,
      text: "PornGuard AI is not running. Reload the extension.",
    };
  }

  if (engine.privacyConsent === false) {
    return {
      state: "consent_required",
      tone: "warn",
      done: true,
      text: "Review the privacy disclosure on the welcome page to enable site blocking and AI checks.",
    };
  }

  const ready = Boolean(engine.ready);
  const unavailable = Boolean(engine.unavailable);
  const modelFree = Boolean(engine.modelFree) || engine.provider === "none";
  const rulesWorking = ruleMode === "redirect" || ruleMode === "block";
  const rulesFull = ruleMode === "redirect" && !ruleError;

  if (!rulesWorking) {
    if (ready) {
      return {
        state: "rules_unavailable",
        tone: "bad",
        done: true,
        text: "Site blocking is off. The AI still checks pictures.",
      };
    }
    if (modelFree) {
      return {
        state: "rules_unavailable",
        tone: "bad",
        done: true,
        text: "Protection is not working. Site blocking and keyword filtering are off in this build.",
      };
    }
    if (unavailable) {
      return {
        state: "rules_unavailable",
        tone: "bad",
        done: true,
        text: "Protection is not working. Site blocking is off and the AI cannot run.",
      };
    }
    return {
      state: "rules_unavailable",
      tone: "bad",
      done: false,
      text: "Site blocking is off. The AI is starting.",
    };
  }

  if (unavailable) {
    if (modelFree) {
      if (ruleMode === "redirect" && !ruleError) {
        return {
          state: "model_free",
          tone: "bad",
          done: true,
          aiAvailable: false,
          text: "AI image detection is unavailable in this build. Site and keyword filtering still work, but pictures and videos are not checked.",
        };
      }
      return {
        state: "partial",
        tone: "warn",
        done: true,
        aiAvailable: false,
        text:
          ruleMode === "block"
            ? "Protection is partial. AI image detection is unavailable and the block page is off. Site and keyword filtering still work."
            : "Protection is partial. AI image detection is unavailable and some site rules are limited.",
      };
    }
    if (ruleMode === "redirect" && !ruleError) {
      return {
        state: "ai_unavailable",
        tone: "bad",
        done: true,
        text: "The AI cannot run here. Site blocking still works.",
      };
    }
    return {
      state: "partial",
      tone: "warn",
      done: true,
      text:
        ruleMode === "block"
          ? "Protection is partial. The AI cannot run and the block page is off."
          : "Protection is partial. The AI cannot run and some site rules are limited.",
    };
  }

  if (ready && rulesFull) {
    return {
      state: "operational",
      tone: "ok",
      done: true,
      text: "Protection is active.",
    };
  }

  if (!rulesFull) {
    if (ready) {
      return {
        state: "partial",
        tone: "warn",
        done: true,
        text:
          ruleMode === "block"
            ? "The AI is ready. Sites are blocked, but the block page cannot show."
            : "The AI is ready. Some site rules did not load.",
      };
    }
    return {
      state: "partial",
      tone: "warn",
      done: false,
      text:
        ruleMode === "block"
          ? "Sites are blocked without the block page. The AI is starting."
          : "Some site rules did not load. The AI is starting.",
    };
  }

  return {
    state: "starting",
    tone: "",
    done: false,
    text: "AI starting. The first check takes a few seconds.",
  };
}


export const SETTINGS_VERSION = 1;

export function normalizeSettings(saved) {
  const s = saved || {};
  const mod = normalizeModerationSettings(s);
  const merged = {
    ...DEFAULTS,
    ...s,
    categories: { ...DEFAULTS.categories, ...(s.categories || {}) },
    shortsPlatforms: normalizeShortsPlatforms(s.shortsPlatforms),
    settingsVersion: SETTINGS_VERSION,
    aiSiteExitMode: ["off", "explicit_only", "explicit_and_suggestive"].includes(s.aiSiteExitMode)
      ? s.aiSiteExitMode
      : DEFAULTS.aiSiteExitMode,
    moderationProfile: mod.profile,
    moderationSuggestiveAction: mod.suggestiveAction,
    moderationUncertainAction: mod.uncertainAction,
    moderationExplicitThreshold: mod.explicitThreshold,
    moderationSuggestiveThreshold: mod.suggestiveThreshold,
    moderationLowConfidenceThreshold: mod.lowConfidenceThreshold,
    customModerationSuggestiveAction: SUGGESTIVE_ACTIONS.includes(s.customModerationSuggestiveAction)
      ? s.customModerationSuggestiveAction
      : (SUGGESTIVE_ACTIONS.includes(s.moderationSuggestiveAction) ? s.moderationSuggestiveAction : DEFAULTS.customModerationSuggestiveAction),
    customModerationUncertainAction: UNCERTAIN_ACTIONS.includes(s.customModerationUncertainAction)
      ? s.customModerationUncertainAction
      : (UNCERTAIN_ACTIONS.includes(s.moderationUncertainAction) ? s.moderationUncertainAction : DEFAULTS.customModerationUncertainAction),
  };
  return merged;
}


export const PROTECTION_PROFILES = Object.freeze({
  balanced: Object.freeze({ moderationProfile: "balanced", moderationSuggestiveAction: "blur", moderationUncertainAction: "uncertain" }),
  more_protective: Object.freeze({ moderationProfile: "more_protective", moderationSuggestiveAction: "block", moderationUncertainAction: "blur" }),
  custom: Object.freeze({ moderationProfile: "custom" }),
});

export const CANONICAL_PROTECTION_PROFILES = Object.freeze(["balanced", "more_protective", "custom"]);

export function validateProtectionProfile(profile) {
  return CANONICAL_PROTECTION_PROFILES.includes(profile);
}

export function protectionProfileFromSettings(settings) {
  const profile = settings && settings.moderationProfile;
  return validateProtectionProfile(profile) ? profile : "balanced";
}

export function applyProtectionProfile(profile, currentSettings = {}) {
  const preset = PROTECTION_PROFILES[profile];
  if (!preset) return null;
  const current = currentSettings || {};
  if (profile === "custom") {
    return {
      moderationProfile: "custom",
      moderationSuggestiveAction:
        current.customModerationSuggestiveAction ||
        current.moderationSuggestiveAction ||
        "blur",
      moderationUncertainAction:
        current.customModerationUncertainAction ||
        current.moderationUncertainAction ||
        "uncertain",
    };
  }
  return {
    ...preset,
    customModerationSuggestiveAction:
      current.moderationProfile === "custom"
        ? current.moderationSuggestiveAction
        : (current.customModerationSuggestiveAction || null),
    customModerationUncertainAction:
      current.moderationProfile === "custom"
        ? current.moderationUncertainAction
        : (current.customModerationUncertainAction || null),
  };
}
