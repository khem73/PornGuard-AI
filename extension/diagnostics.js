// PornGuard AI diagnostic report helpers. Pure functions only.

export function buildDiagnostic({ settings, engine, aiAvailable, extensionVersion }) {
  const s = settings || {};
  const e = engine;
  return {
    generatedAt: new Date().toISOString(),
    extensionVersion: extensionVersion || "",
    buildType: "model-free",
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