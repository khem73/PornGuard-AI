// PornGuard AI diagnostic report helpers. Pure functions only.
// The export contains counts, states and error categories only. It never
// includes URLs, domains, keywords, messages, image data or matched text.

import { describeAiStatus } from "./ai_status.js";
import { averageLatencyMs, normalizeActivity, successfulScanRate } from "./activity.js";
import { normalizeShortsPlatforms } from "./shorts_settings.js";

export function buildDiagnostic({
  settings,
  engine,
  aiAvailable,
  extensionVersion,
  ruleMode = "",
  ruleError = "",
  activity = null,
} = {}) {
  const s = settings || {};
  const e = engine;
  const status = describeAiStatus({ settings: s, engine: e, ruleMode, ruleError });
  const act = normalizeActivity(activity);
  const shortsPrefs = normalizeShortsPlatforms(s.shortsPlatforms);
  const capabilities = {};
  for (const [key, value] of Object.entries(status.capabilities || {})) {
    capabilities[key] = Boolean(value && value.available);
  }
  const runtime = e && e.runtime && typeof e.runtime === "object" ? e.runtime : null;
  const initialization = runtime && runtime.initialization ? runtime.initialization : null;
  return {
    generatedAt: new Date().toISOString(),
    extensionVersion: extensionVersion || "",
    buildType: status.buildType,
    runtimeState: status.runtimeState,
    protectionEnabled: Boolean(s.enabled),
    blockAdult: Boolean(s.blockAdult),
    ruleEngineAvailable: Boolean(e && !e.error),
    activeRuleCount: Number((e && e.ruleCount) || 0),
    customBlockedCount: (s.customBlock || []).length,
    allowlistedCount: (s.allowList || []).length,
    aiAvailable: Boolean(aiAvailable),
    capabilities,
    shorts: {
      masterEnabled: s.shorts === true,
      platforms: {
        youtube: Boolean(shortsPrefs.youtube),
        instagram: Boolean(shortsPrefs.instagram),
        facebook: Boolean(shortsPrefs.facebook),
      },
    },
    activity: {
      unit: "scan-attempts",
      since: act.since,
      updatedAt: act.updatedAt,
      imagesScanned: act.imagesScanned,
      imagesFlagged: act.imagesFlagged,
      videoFramesScanned: act.videoFramesScanned,
      videoFramesFlagged: act.videoFramesFlagged,
      failedInference: act.failedInference,
      failureCodes: { ...(act.failureCodes || {}) },
      unavailableCaptures: act.unavailableCaptures,
      notScanned: act.notScanned,
      unavailableBuild: act.unavailableBuild,
      queueFailures: act.queueFailures,
      timeouts: act.timeouts,
      averageLatencyMs: averageLatencyMs(act),
      successfulScanRatePercent: successfulScanRate(act),
      accuracy: "NOT MEASURED",
    },
    engineRuntime: runtime
      ? {
          executionProvider: String(runtime.executionProvider || ""),
          initializationOutcome: initialization ? String(initialization.outcome || "") : "",
          initializationMs: initialization && Number.isFinite(initialization.ms) ? initialization.ms : null,
          inferenceCompleted: Number(runtime.inferenceCompleted || 0),
          inferenceFailed: Number(runtime.inferenceFailed || 0),
          averageInferenceMs: runtime.avgInferenceMs === null || runtime.avgInferenceMs === undefined ? null : Number(runtime.avgInferenceMs),
          maxInferenceMs: runtime.maxInferenceMs === null || runtime.maxInferenceMs === undefined ? null : Number(runtime.maxInferenceMs),
          timeouts: Number(runtime.timeouts || 0),
          queueFailures: Number(runtime.queueFailures || 0),
        }
      : null,
    featureAvailability: {
      domainBlocking: true,
      keywordBlocking: true,
      aiImageDetection: Boolean(aiAvailable),
    },
    errorCategories: e && e.error ? ["engine-error"] : [],
  };
}

const SENSITIVE_KEYS = ["url", "imageUrl", "pageText", "pixels", "frame", "title", "hostname", "path", "host"];

export function redactDiagnostics(obj, seen = new WeakSet()) {
  if (obj === null || obj === undefined) return obj;
  if (typeof obj !== "object") return obj;
  if (seen.has(obj)) return "[circular]";
  seen.add(obj);
  if (Array.isArray(obj)) return obj.map((v) => redactDiagnostics(v, seen));
  const out = {};
  for (const [k, v] of Object.entries(obj)) {
    const lower = k.toLowerCase();
    if (SENSITIVE_KEYS.some((s) => lower.includes(s.toLowerCase()))) {
      out[k] = "[redacted]";
    } else {
      out[k] = redactDiagnostics(v, seen);
    }
  }
  return out;
}
