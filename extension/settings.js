// PornGuard AI settings. One place, so every page and the worker agree.
//
// The old keys keep their names: `enabled`, `mode`, `sensitivity` and
// `revealSuggestive`. A user who updates keeps their choice.

export const DEFAULTS = {
  // Content protection (AI)
  enabled: true,
  mode: "blur",
  sensitivity: "medium",
  revealSuggestive: true,

  // Feature cards
  blockAdult: true, // adult websites + the AI that finds new ones
  shorts: true, // Shorts / Reels feeds
  safeSearch: true,
  quotes: true,
  customMessage: "",
  redirectUrl: "",

  // Commitment
  longSentence: false,
  lockUntil: 0,

  // Categories
  categories: { gaming: false, gambling: false, dating: false, social: false },

  // User lists
  customBlock: [],
  allowList: [],

  // Needs the partner service. Kept here so the page can show the state.
  partnerEmail: "",
};

// The user must type this to turn protection off when Long Sentence is on.
export const CONFIRM_SENTENCE = "I choose to protect myself.";

// A switch that turns one of these off is a "protection change".
export const PROTECTED_KEYS = ["enabled", "blockAdult", "shorts", "safeSearch", "categories"];

export async function getSettings() {
  const { settings } = await chrome.storage.local.get("settings");
  const saved = settings || {};
  return {
    ...DEFAULTS,
    ...saved,
    categories: { ...DEFAULTS.categories, ...(saved.categories || {}) },
  };
}

export async function saveSettings(patch) {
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
// domain name.
export function cleanDomain(value) {
  let text = String(value || "").trim().toLowerCase();
  if (!text) return "";
  text = text.replace(/^[a-z]+:\/\//, "").replace(/^www\./, "");
  text = text.split(/[/?#]/)[0].replace(/:\d+$/, "");
  if (!/^[a-z0-9-]+(\.[a-z0-9-]+)+$/.test(text)) return "";
  return text;
}

export function hostAllowed(host, allowList) {
  const name = String(host || "").toLowerCase();
  return (allowList || []).some((d) => name === d || name.endsWith("." + d));
}
