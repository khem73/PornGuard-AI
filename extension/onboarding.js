// Versioned first-run onboarding state for PornGuard AI.

export const ONBOARDING_VERSION = 1;

export function defaultOnboardingState() {
  return { version: ONBOARDING_VERSION, completed: false, step: 0, updatedAt: Date.now() };
}

export function normalizeOnboardingState(raw) {
  if (!raw || typeof raw !== "object") return defaultOnboardingState();
  const version = typeof raw.version === "number" ? raw.version : 0;
  if (version < 1) return defaultOnboardingState();
  return {
    version: ONBOARDING_VERSION,
    completed: !!raw.completed,
    step: Number.isInteger(raw.step) && raw.step >= 0 ? raw.step : 0,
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

// Interactive controls (browser-only).
if (typeof document !== "undefined") {
  const versionEl = document.getElementById("version");
  try {
    if (versionEl && chrome && chrome.runtime && chrome.runtime.getManifest) {
      versionEl.textContent = chrome.runtime.getManifest().version || "";
    }
  } catch (e) {}
  const settingsBtn = document.getElementById("settings");
  if (settingsBtn) {
    settingsBtn.addEventListener("click", () => {
      try { chrome.runtime.openOptionsPage && chrome.runtime.openOptionsPage(); } catch (e) {}
    });
  }
  const doneBtn = document.getElementById("done");
  if (doneBtn) {
    doneBtn.addEventListener("click", async () => {
      try { await saveOnboardingState({ version: ONBOARDING_VERSION, completed: true, step: 6, updatedAt: Date.now() }); } catch (e) {}
      try { window.close(); } catch (e) {}
    });
  }
}
