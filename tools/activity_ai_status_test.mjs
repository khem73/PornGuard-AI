// Phase 2D unit tests: activity statistics, AI runtime status, diagnostics.
// Run from the guardian folder:  "$FREEBUFF_BUN" tools/activity_ai_status_test.mjs

import {
  ACTIVITY_DEFINITIONS,
  ACTIVITY_UNIT,
  averageLatencyMs,
  emptyActivity,
  normalizeActivity,
  recordAttempt,
  recordEvent,
  successfulScanRate,
} from "../extension/activity.js";
import { describeAiStatus } from "../extension/ai_status.js";
import { buildDiagnostic } from "../extension/diagnostics.js";

let pass = 0;
let fail = 0;
function check(name, ok, extra = "") {
  if (ok) {
    pass += 1;
    console.log(`  ok   ${name}`);
  } else {
    fail += 1;
    console.log(`  FAIL ${name}${extra ? ` -> ${extra}` : ""}`);
  }
}

console.log("activity: empty and normalize");
{
  const a = emptyActivity(1000);
  check("unit is scan attempts", a.unit === ACTIVITY_UNIT && a.unit === "scan-attempts");
  check("all counters start at zero", ["imagesScanned", "imagesFlagged", "videoFramesScanned", "videoFramesFlagged", "failedInference", "unavailableCaptures", "notScanned", "unavailableBuild"].every((k) => a[k] === 0));
  check("definitions cover required counters", ["imagesScanned", "imagesFlagged", "videoFramesScanned", "videoFramesFlagged", "failedInference", "unavailableCaptures", "notScanned"].every((k) => ACTIVITY_DEFINITIONS.some((d) => d.key === k && d.definition.length > 10)));
  const n = normalizeActivity({ imagesScanned: -5, failedInference: "7", notScanned: 2.9, bogus: 99, since: 500 });
  check("negative and invalid values clamp", n.imagesScanned === 0 && n.failedInference === 7 && n.notScanned === 2 && n.bogus === undefined);
  check("since kept when positive", n.since === 500);
  check("null becomes empty", normalizeActivity(null).imagesScanned === 0);
  check("no accuracy field is stored", !("accuracy" in a));
}

console.log("activity: scan attempts are counted separately");
{
  const a = emptyActivity(1);
  recordAttempt(a, { kind: "image", verdict: "safe", latencyMs: 50.4 });
  recordAttempt(a, { kind: "image", verdict: "explicit", latencyMs: 200 });
  recordAttempt(a, { kind: "image", verdict: "suggestive", latencyMs: 100 });
  check("three image attempts counted", a.imagesScanned === 3);
  check("explicit and suggestive flagged", a.imagesFlagged === 2);
  check("safe is not flagged", a.imagesScanned - a.imagesFlagged === 1);
  recordAttempt(a, { kind: "video_frame", verdict: "safe", latencyMs: 80 });
  recordAttempt(a, { kind: "video_frame", verdict: "explicit", latencyMs: 90 });
  check("video frames counted separately", a.videoFramesScanned === 2 && a.videoFramesFlagged === 1);
  check("video frames not added to images", a.imagesScanned === 3);
  check("average latency uses valid verdicts", averageLatencyMs(a) === Math.round((50 + 200 + 100 + 80 + 90) / 5), String(averageLatencyMs(a)));
  check("successful scan rate is 100%", successfulScanRate(a) === 100);
  check("latency max is kept", a.latencyMaxMs === 200);
}

console.log("activity: failures are never counted as scanned or clean");
{
  const a = emptyActivity(1);
  recordAttempt(a, { kind: "image", verdict: null, errorCode: "fetch-failed" });
  recordAttempt(a, { kind: "image", verdict: null, errorCode: "ai-failed" });
  recordAttempt(a, { kind: "video_frame", verdict: null, errorCode: "ai-unavailable" });
  check("three failed attempts counted", a.failedInference === 3);
  check("failures add no scanned images", a.imagesScanned === 0);
  check("failures add no scanned frames", a.videoFramesScanned === 0);
  check("failures add no flagged items", a.imagesFlagged === 0 && a.videoFramesFlagged === 0);
  check("scan rate is 0% with only failures", successfulScanRate(a) === 0);
  check("latency is not recorded for failures", averageLatencyMs(a) === null);

  recordAttempt(a, { kind: "image", verdict: null, errorCode: "busy" });
  recordAttempt(a, { kind: "image", verdict: null, errorCode: "inference-timeout" });
  check("busy counted as transient queue pressure, not a terminal failure", a.queueFailures === 1 && a.failedInference === 4);
  check("timeout counted separately", a.timeouts === 1);

  recordAttempt(a, { kind: "image", verdict: null, errorCode: "model-not-bundled" });
  check("model-free attempt counted separately from failures", a.unavailableBuild === 1 && a.failedInference === 4);
  check("model-free attempt is not clean", a.imagesScanned === 0);

  recordAttempt(a, { kind: "image", verdict: "bogus" });
  check("invalid verdict is a failure, not clean", a.failedInference === 5 && a.imagesScanned === 0);

  // Failure codes group failed attempts by cause without touching other counters.
  check("failure codes start empty", Object.keys(emptyActivity(1).failureCodes).length === 0);
  const fb = emptyActivity(1);
  recordAttempt(fb, { kind: "image", verdict: null, errorCode: "decode-failed" });
  recordAttempt(fb, { kind: "image", verdict: null, errorCode: "decode-failed" });
  recordAttempt(fb, { kind: "video_frame", verdict: null, errorCode: "inference-timeout" });
  recordAttempt(fb, { kind: "image", verdict: null, errorCode: "busy" });
  recordAttempt(fb, { kind: "image", verdict: null, errorCode: "model-not-bundled" });
  recordAttempt(fb, { kind: "image", verdict: "safe", latencyMs: 10 });
  check("decode failures grouped by code", fb.failureCodes["decode-failed"] === 2);
  check("timeouts grouped by code", fb.failureCodes["inference-timeout"] === 1);
  check("busy is not in failure codes", !("busy" in fb.failureCodes));
  check("model-unavailable is not in failure codes", !("model-not-bundled" in fb.failureCodes));
  check("success is not in failure codes", Object.keys(fb.failureCodes).length === 2);
  recordAttempt(fb, { kind: "image", verdict: null, errorCode: "../bad key" });
  check("unsafe failure code becomes unknown", fb.failureCodes.unknown === 1);
  const many = emptyActivity(1);
  for (let i = 0; i < 24; i += 1) recordAttempt(many, { kind: "image", verdict: null, errorCode: `code-${i}` });
  check("failure code keys are bounded", Object.keys(many.failureCodes).length === 20 && many.failedInference === 24);
}

console.log("activity: failure codes survive normalize and export");
{
  const n = normalizeActivity({ failedInference: 3, failureCodes: { "decode-failed": 2, "bad key": 5, negative: -1, "fetch-failed": "1" } });
  check("known failure codes kept and clamped", n.failureCodes["decode-failed"] === 2 && n.failureCodes["fetch-failed"] === 1);
  check("invalid failure codes dropped", !("bad key" in n.failureCodes) && !("negative" in n.failureCodes));
  check("failureCodes is a fresh object per activity", normalizeActivity(null).failureCodes !== normalizeActivity(null).failureCodes);
}

console.log("activity: media events and double-count avoidance");
{
  const a = emptyActivity(1);
  recordAttempt(a, { kind: "image", verdict: "safe", latencyMs: 10 });
  recordEvent(a, "notScanned", 3);
  recordEvent(a, "notScanned", 2);
  recordEvent(a, "captureUnavailable", 1);
  recordEvent(a, "captureUnavailable", 1);
  recordEvent(a, "unknown", 5);
  check("notScanned accumulates per-element events", a.notScanned === 5);
  check("captureUnavailable accumulates events", a.unavailableCaptures === 2);
  check("unknown events are ignored", a.failedInference === 0 && a.imagesScanned === 1);
  check("event counts are bounded per event", recordEvent(emptyActivity(1), "captureUnavailable", 99999).unavailableCaptures === 1000);
  const b = emptyActivity(1);
  recordAttempt(b, { kind: "image", verdict: "safe" });
  recordAttempt(b, { kind: "image", verdict: "safe" });
  recordAttempt(b, { kind: "image", verdict: "safe" });
  check("repeated attempts count as three attempts, not unique media", b.imagesScanned === 3);
  check("successful scan rate has no data with zero attempts", successfulScanRate(emptyActivity(1)) === null);
}

console.log("ai status: build type separate from runtime state");
{
  const baseSettings = { enabled: true, blockAdult: true };
  const disabled = describeAiStatus({ settings: { enabled: false }, engine: { ready: true }, ruleMode: "redirect" });
  check("disabled state", disabled.runtimeState === "disabled" && disabled.runtimeLabel === "Disabled");
  check("disabled capabilities false", Object.values(disabled.capabilities).every((c) => c.available === false));
  check("all required capabilities present", ["websiteFiltering", "urlKeywordBlocking", "pageTextMatching", "imageScanning", "videoPosterScanning", "videoFrameSampling"].every((k) => k in disabled.capabilities));
  check("accuracy is not part of status", !("accuracy" in disabled));

  const noEngine = describeAiStatus({ settings: baseSettings, engine: null, ruleMode: "redirect" });
  check("missing engine is unavailable", noEngine.runtimeState === "unavailable" && noEngine.reason === "engine-unavailable");

  const consentRequired = describeAiStatus({
    settings: baseSettings,
    engine: { ready: false, loading: false, unavailable: null, privacyConsent: false, provider: "notsosafety" },
    ruleMode: "off",
  });
  check("unaccepted privacy disclosure has a distinct runtime state", consentRequired.runtimeState === "consent_required" && consentRequired.reason === "privacy-disclosure-not-accepted");
  check("consent required status has a clear label", consentRequired.runtimeLabel === "Privacy disclosure required");
  check("all active scanning capabilities remain off until consent", Object.values(consentRequired.capabilities).every((cap) => cap.available === false));
  check("capability reasons identify missing privacy consent", Object.values(consentRequired.capabilities).every((cap) => cap.reason === "privacy-disclosure-not-accepted"));

  const initPending = describeAiStatus({ settings: baseSettings, engine: { ready: false, loading: false, unavailable: null }, ruleMode: "redirect" });
  check("not-started engine is initializing", initPending.runtimeState === "initializing" && initPending.reason === "model-not-started");
  const initLoading = describeAiStatus({ settings: baseSettings, engine: { ready: false, loading: true, unavailable: null }, ruleMode: "redirect" });
  check("loading engine is initializing", initLoading.runtimeState === "initializing" && initLoading.reason === "model-loading");
  check("image scanning unavailable while initializing", initLoading.capabilities.imageScanning.available === false);
  check("website filtering available while initializing", initLoading.capabilities.websiteFiltering.available === true);

  const ready = describeAiStatus({
    settings: baseSettings,
    engine: { ready: true, unavailable: null, provider: "nudenet", runtime: {} },
    ruleMode: "redirect",
  });
  check("ready engine with working rules is ready", ready.runtimeState === "ready" && ready.buildType === "model-backed");
  check("ready image capability true", ready.capabilities.imageScanning.available === true);
  check("video capabilities not overclaimed", ready.capabilities.videoPosterScanning.available === false && ready.capabilities.videoFrameSampling.available === false);

  const rulesFailed = describeAiStatus({
    settings: baseSettings,
    engine: { ready: true, unavailable: null, provider: "nudenet" },
    ruleMode: "failed",
  });
  check("rules failure gives partially available", rulesFailed.runtimeState === "partially_available");
  check("AI image capability still available with rules failed", rulesFailed.capabilities.imageScanning.available === true);
  check("website filtering unavailable with rules failed", rulesFailed.capabilities.websiteFiltering.available === false);

  const blockError = describeAiStatus({
    settings: baseSettings,
    engine: { ready: true, unavailable: null, provider: "nudenet" },
    ruleMode: "block",
    ruleError: "bad rule",
  });
  check("block mode with error is partially available", blockError.runtimeState === "partially_available");

  const unavailable = describeAiStatus({
    settings: baseSettings,
    engine: { ready: false, loading: false, unavailable: "invalid-config", provider: "nudenet" },
    ruleMode: "redirect",
  });
  check("engine unavailable state", unavailable.runtimeState === "unavailable" && unavailable.reason === "invalid-config");
  check("unavailable image capability", unavailable.capabilities.imageScanning.available === false);

  const modelFree = describeAiStatus({
    settings: baseSettings,
    engine: { ready: false, loading: false, unavailable: "model-not-bundled", modelFree: true, provider: "none" },
    ruleMode: "redirect",
  });
  check("model-free runtime is flagged", modelFree.modelFree === true && typeof modelFree.buildType === "string");
  check("model-free runtime is unavailable", modelFree.runtimeState === "unavailable" && modelFree.reason === "model-not-bundled");
  check("model-free keeps site/keyword/title capabilities", modelFree.capabilities.websiteFiltering.available && modelFree.capabilities.urlKeywordBlocking.available && modelFree.capabilities.pageTextMatching.available);
  check("model-free image/video capabilities are unavailable", !modelFree.capabilities.imageScanning.available && !modelFree.capabilities.videoPosterScanning.available && !modelFree.capabilities.videoFrameSampling.available);
  check("every capability has a label", Object.values(modelFree.capabilities).every((c) => typeof c.label === "string" && c.label.length > 3));
}

console.log("diagnostics: extended privacy-safe report");
{
  const sentinels = ["PRIVATE_DOMAIN_XYZ", "PRIVATE_KEYWORD_XYZ", "PRIVATE_MESSAGE_XYZ", "PRIVATE_RULE_ERROR_XYZ", "PRIVATE_URL_XYZ"];
  const settings = {
    enabled: true,
    blockAdult: true,
    shorts: true,
    shortsPlatforms: { youtube: true, instagram: false, facebook: true },
    customBlock: [{ hostname: sentinels[0], enabled: true, includeSubdomains: true }],
    allowList: [],
    customKeywords: [{ id: "1", text: sentinels[1], enabled: true, scopes: ["url"], matchMode: "exact_phrase" }],
    customMessage: sentinels[2],
    redirectUrl: `https://${sentinels[4]}/x`,
  };
  const engine = {
    ready: true,
    provider: "nudenet",
    ruleCount: 12,
    error: sentinels[3],
    runtime: {
      executionProvider: "wasm",
      initialization: { outcome: "success", ms: 321, error: "PRIVATE_INIT_ERROR_XYZ" },
      inferenceCompleted: 4,
      inferenceFailed: 1,
      avgInferenceMs: 145,
      maxInferenceMs: 300,
      timeouts: 0,
      queueFailures: 0,
    },
  };
  const a = emptyActivity(1000);
  recordAttempt(a, { kind: "image", verdict: "safe", latencyMs: 120 });
  recordAttempt(a, { kind: "image", verdict: "explicit", latencyMs: 180 });
  recordAttempt(a, { kind: "video_frame", verdict: "safe", latencyMs: 100 });
  recordAttempt(a, { kind: "image", verdict: null, errorCode: "fetch-failed" });
  recordEvent(a, "notScanned", 2);
  const r = buildDiagnostic({
    settings,
    engine,
    aiAvailable: true,
    extensionVersion: "0.14.1",
    ruleMode: "redirect",
    activity: a,
  });
  const json = JSON.stringify(r);
  sentinels.forEach((s) => check(`sentinel absent: ${s}`, !json.includes(s)));
  check("raw init error text absent", !json.includes("PRIVATE_INIT_ERROR_XYZ"));
  check("activity counts exported", r.activity.imagesScanned === 2 && r.activity.imagesFlagged === 1 && r.activity.videoFramesScanned === 1 && r.activity.failedInference === 1 && r.activity.notScanned === 2);
  check("activity unit is scan attempts", r.activity.unit === "scan-attempts");
  check("accuracy explicitly NOT MEASURED", r.activity.accuracy === "NOT MEASURED");
  check("average latency exported", r.activity.averageLatencyMs === 133, String(r.activity.averageLatencyMs));
  check("successful scan rate is 75% (not accuracy)", r.activity.successfulScanRatePercent === 75);
  check("capabilities exported as booleans", Object.values(r.capabilities).every((v) => typeof v === "boolean"));
  check("shorts prefs exported as booleans", r.shorts.masterEnabled === true && r.shorts.platforms.instagram === false && r.shorts.platforms.youtube === true);
  check("engine runtime exported", r.engineRuntime.executionProvider === "wasm" && r.engineRuntime.initializationMs === 321 && r.engineRuntime.initializationOutcome === "success");
  check("failure code breakdown exported", r.activity.failureCodes["fetch-failed"] === 1 && Object.keys(r.activity.failureCodes).length === 1);
  check("runtime average inference exported", r.engineRuntime.averageInferenceMs === 145 && r.engineRuntime.maxInferenceMs === 300);
  check("runtime error category only", r.errorCategories.length === 1 && r.errorCategories[0] === "engine-error");
  check("engine error gives unavailable runtime state", r.runtimeState === "unavailable", r.runtimeState);
  const r2 = buildDiagnostic({ settings: { enabled: false, blockAdult: false }, engine: { ruleCount: 0 }, aiAvailable: false, extensionVersion: "x" });
  check("disabled diagnostic state", r2.runtimeState === "disabled" && r2.activity.imagesScanned === 0 && r2.engineRuntime === null && r2.activity.averageLatencyMs === null);
  const r3 = buildDiagnostic({ settings: { enabled: true, blockAdult: true }, engine: { ready: true, provider: "nudenet" }, aiAvailable: true, extensionVersion: "x", ruleMode: "redirect" });
  check("diagnostic without activity has zero counters", r3.activity.imagesScanned === 0 && r3.activity.failedInference === 0);
}

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
