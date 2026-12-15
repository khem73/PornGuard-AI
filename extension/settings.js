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

  const ready = Boolean(engine.ready);
  const unavailable = Boolean(engine.unavailable);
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
