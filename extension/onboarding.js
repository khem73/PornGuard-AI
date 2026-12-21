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
