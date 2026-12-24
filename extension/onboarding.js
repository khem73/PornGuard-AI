// Versioned first-run onboarding state for PornGuard AI.
// Disclosure v2 explicitly covers page keyword scopes, sampled video, and original-host metadata.

import { MODEL_FREE, MODEL_FREE_REASON } from "./ai_config.js";
import { getSettings, saveSettings, applyProtectionProfile } from "./settings.js";

export const ONBOARDING_VERSION = 1;
export const PRIVACY_DISCLOSURE_VERSION = 2;
export const ONBOARDING_STEPS = Object.freeze([
  "welcome",
  "capabilities",
  "privacy",
  "model",
  "profile",
  "preferences",
  "complete",
]);

export function defaultPrivacyDisclosure() {
  return { version: PRIVACY_DISCLOSURE_VERSION, accepted: false, acceptedAt: null, reviewedAt: null };
}

export function defaultOnboardingState() {
  return { version: ONBOARDING_VERSION, completed: false, step: 0, profile: "balanced", updatedAt: Date.now(), privacyDisclosure: defaultPrivacyDisclosure() };
}

export function normalizeOnboardingState(raw) {
  if (!raw || typeof raw !== "object") return defaultOnboardingState();
  const version = typeof raw.version === "number" ? raw.version : 0;
  if (version < 1) return defaultOnboardingState();
  const step = Number.isInteger(raw.step) && raw.step >= 0 && raw.step < ONBOARDING_STEPS.length
    ? raw.step
    : 0;
  const profile = ["balanced", "more_protective", "custom"].includes(raw.profile) ? raw.profile : "balanced";
  let privacyDisclosure = raw.privacyDisclosure && typeof raw.privacyDisclosure === "object" ? raw.privacyDisclosure : null;
  if (!privacyDisclosure) {
    // No implicit acceptance: a missing disclosure record means not accepted,
    // even for legacy completed installs. The user must review the current
    // disclosure version before consent is granted.
    privacyDisclosure = defaultPrivacyDisclosure();
  } else {
    privacyDisclosure = {
      version: typeof privacyDisclosure.version === "number" ? privacyDisclosure.version : 0,
      accepted: !!privacyDisclosure.accepted,
      acceptedAt: typeof privacyDisclosure.acceptedAt === "number" ? privacyDisclosure.acceptedAt : null,
      reviewedAt: typeof privacyDisclosure.reviewedAt === "number" ? privacyDisclosure.reviewedAt : null,
    };
    // Consent is valid only for the current disclosure version.
    if (privacyDisclosure.version !== PRIVACY_DISCLOSURE_VERSION) {
      privacyDisclosure.accepted = false;
      privacyDisclosure.acceptedAt = null;
    }
  }
  return {
    version: ONBOARDING_VERSION,
    completed: !!raw.completed,
    step,
    profile,
    updatedAt: typeof raw.updatedAt === "number" ? raw.updatedAt : Date.now(),
    privacyDisclosure,
  };
}

export async function loadOnboardingState() {
  try {
    const { onboarding } = await chrome.storage.local.get("onboarding");
    return normalizeOnboardingState(onboarding);
  } catch (e) {
    return defaultOnboardingState();
  }
}

export async function saveOnboardingState(state) {
  let merged = state;
  if (state && (state.privacyDisclosure === undefined)) {
    try {
      const existing = await loadOnboardingState();
      merged = { ...existing, ...state, privacyDisclosure: existing.privacyDisclosure };
    } catch (e) {}
  }
  const normalized = normalizeOnboardingState(merged);
  await chrome.storage.local.set({ onboarding: normalized });
  return normalized;
}

export async function completeOnboarding(profile = "balanced") {
  const current = await getSettings();
  const patch = applyProtectionProfile(profile, current);
  if (patch) await saveSettings(patch);
  // Preserve the existing privacy disclosure state; never grant consent here.
  const existing = await loadOnboardingState();
  return saveOnboardingState({
    version: ONBOARDING_VERSION,
    completed: true,
    step: ONBOARDING_STEPS.length - 1,
    profile,
    updatedAt: Date.now(),
    privacyDisclosure: existing.privacyDisclosure || defaultPrivacyDisclosure(),
  });
}

export async function acceptPrivacyDisclosure(profile = "balanced") {
  const current = await getSettings();
  const patch = applyProtectionProfile(profile, current);
  if (patch) await saveSettings({ ...patch, enabled: true, blockAdult: true });
  else await saveSettings({ enabled: true, blockAdult: true });
  const state = await loadOnboardingState();
  const next = {
    ...state,
    completed: true,
    step: ONBOARDING_STEPS.length - 1,
    profile,
    updatedAt: Date.now(),
    privacyDisclosure: {
      version: PRIVACY_DISCLOSURE_VERSION,
      accepted: true,
      acceptedAt: Date.now(),
      reviewedAt: Date.now(),
    },
  };
  return saveOnboardingState(next);
}

export async function declinePrivacyDisclosure() {
  await saveSettings({ enabled: false, blockAdult: false });
  const state = await loadOnboardingState();
  const next = {
    ...state,
    completed: true,
    step: ONBOARDING_STEPS.length - 1,
    updatedAt: Date.now(),
    privacyDisclosure: {
      version: PRIVACY_DISCLOSURE_VERSION,
      accepted: false,
      acceptedAt: null,
      reviewedAt: Date.now(),
    },
  };
  return saveOnboardingState(next);
}

export async function isPrivacyConsentGranted() {
  try {
    const state = await loadOnboardingState();
    const pd = state && state.privacyDisclosure;
    return !!(pd && pd.accepted === true && pd.version === PRIVACY_DISCLOSURE_VERSION);
  } catch (e) {
    return false;
  }
}

export async function resetPrivacyDisclosure() {
  const state = await loadOnboardingState();
  const next = { ...state, privacyDisclosure: defaultPrivacyDisclosure(), updatedAt: Date.now() };
  await saveOnboardingState(next);
  // Revoke consent in settings too.
  try { await saveSettings({ enabled: false, blockAdult: false }); } catch (e) {}
  return next;
}

// Interactive controls (browser-only).
if (typeof document !== "undefined") {
  const versionEl = document.getElementById("version");
  try {
    if (versionEl && chrome && chrome.runtime && chrome.runtime.getManifest) {
      versionEl.textContent = chrome.runtime.getManifest().version || "";
    }
  } catch (e) {}

  const modelStatus = document.getElementById("modelStatus");
  if (modelStatus) {
    modelStatus.textContent = MODEL_FREE
      ? "This build does not include AI image detection. Website and keyword filtering still work."
      : "Image detection is available in this build when the local model is ready.";
  }

  const profileSelect = document.getElementById("onboardingProfile");
  if (profileSelect) {
    profileSelect.value = "balanced";
    profileSelect.addEventListener("change", async () => {
      try {
        const current = await getSettings();
        const patch = applyProtectionProfile(profileSelect.value, current);
        if (patch) await saveSettings(patch);
      } catch (e) {}
    });
  }

  const settingsBtn = document.getElementById("settings");
  if (settingsBtn) {
    settingsBtn.addEventListener("click", () => {
      try { chrome.runtime.openOptionsPage && chrome.runtime.openOptionsPage(); } catch (e) {}
    });
  }

  const doneBtn = document.getElementById("done");
  if (doneBtn) {
    doneBtn.addEventListener("click", async () => {
      try {
        const profile = profileSelect ? profileSelect.value : "balanced";
        await completeOnboarding(profile);
      } catch (e) {}
      try { window.close(); } catch (e) {}
    });
  }

  const readCheck = document.getElementById("privacyReadCheck");
  const enableBtn = document.getElementById("enableProtectionBtn");
  const declineBtn = document.getElementById("declineProtectionBtn");
  const statusEl = document.getElementById("privacyStatus");
  if (readCheck && enableBtn) {
    readCheck.addEventListener("change", () => {
      enableBtn.disabled = !readCheck.checked;
    });
  }
  if (enableBtn) {
    enableBtn.addEventListener("click", async () => {
      if (!readCheck || !readCheck.checked) return;
      try {
        const profile = profileSelect ? profileSelect.value : "balanced";
        await acceptPrivacyDisclosure(profile);
        if (statusEl) statusEl.textContent = "Protection enabled. You can change this later in settings.";
      } catch (e) {}
      try { window.close(); } catch (e) {}
    });
  }
  if (declineBtn) {
    declineBtn.addEventListener("click", async () => {
      try {
        await declinePrivacyDisclosure();
        if (statusEl) statusEl.textContent = "Protection not enabled. You can enable it later in settings.";
      } catch (e) {}
      try { window.close(); } catch (e) {}
    });
  }
}
