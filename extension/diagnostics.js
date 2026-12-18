// PornGuard AI diagnostic report helpers. Pure functions only.

import { MODEL_FREE } from "./ai_config.js";

export function buildDiagnostic({ settings, engine, aiAvailable, extensionVersion }) {
  const s = settings || {};
  const e = engine;
  return {
    generatedAt: new Date().toISOString(),
    extensionVersion: extensionVersion || "",
    buildType: MODEL_FREE ? "model-free" : "model-backed",
    protectionEnabled: Boolean(s.enabled),
    blockAdult: Boolean(s.blockAdult),
    ruleEngineAvailable: Boolean(e && !e.error),
    activeRuleCount: Number((e && e.ruleCount) || 0),
    customBlockedCount: (s.customBlock || []).length,
    allowlistedCount: (s.allowList || []).length,
    aiAvailable: Boolean(aiAvailable),
    featureAvailability: {
      domainBlocking: true,
      keywordBlocking: true,
      aiImageDetection: Boolean(aiAvailable),
    },
    // Only a category is reported, never the raw error text, which could
    // contain URLs, paths or other private data.
    errorCategories: e && e.error ? ["engine-error"] : [],
  };
}