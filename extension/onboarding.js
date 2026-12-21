// Versioned first-run onboarding state for PornGuard AI.

import { MODEL_FREE, MODEL_FREE_REASON } from "./ai_config.js";
import { getSettings, saveSettings, applyProtectionProfile } from "./settings.js";

export const ONBOARDING_VERSION = 1;
export const ONBOARDING_STEPS = Object.freeze([
  "welcome",
  "capabilities",
  "privacy",
  "model",
  "profile",
  "preferences",
  "complete",
]);

export function defaultOnboardingState() {
  return { version: ONBOARDING_VERSION, completed: false, step: 0, profile: "balanced", updatedAt: Date.now() };
}

export function normalizeOnboardingState(raw) {
  if (!raw || typeof raw !== "object") return defaultOnboardingState();
  const version = typeof raw.version === "number" ? raw.version : 0;
  if (version < 1) return defaultOnboardingState();
  const step = Number.isInteger(raw.step) && raw.step >= 0 && raw.step < ONBOARDING_STEPS.length
    ? raw.step
    : 0;
  const profile = ["balanced", "more_protective", "custom"].includes(raw.profile) ? raw.profile : "balanced";
  return {
    version: ONBOARDING_VERSION,
    completed: !!raw.completed,
    step,
    profile,
    updatedAt: typeof raw.updatedAt === "number" ? raw.updatedAt : Date.now(),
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
  const normalized = normalizeOnboardingState(state);
  await chrome.storage.local.set({ onboarding: normalized });
  return normalized;
}

export async function completeOnboarding(profile = "balanced") {
  const current = await getSettings();
  const patch = applyProtectionProfile(profile, current);
  if (patch) await saveSettings(patch);
  return saveOnboardingState({ version: ONBOARDING_VERSION, completed: true, step: ONBOARDING_STEPS.length - 1, profile, updatedAt: Date.now() });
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
}
