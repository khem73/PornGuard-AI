// Test-only diagnostics privacy and build-label checks.
// Run from the repository root: bun tools/diagnostics_privacy_test.mjs
//
// The model-free diagnostics module comes from the generated dev/model-free
// copy (python build.py dev). No extension runtime code is changed.

import { buildDiagnostic, redactDiagnostics } from "../extension/diagnostics.js";
import { buildDiagnostic as buildModelFreeDiagnostic } from "../dev/model-free/extension/diagnostics.js";

let passed = 0;
let failed = 0;
const failures = [];

function check(name, ok, extra = "") {
  if (ok) {
    passed += 1;
    console.log(`  ok   ${name}`);
  } else {
    failed += 1;
    failures.push({ name, extra: String(extra).slice(0, 240) });
    console.log(`  FAIL ${name}${extra ? ` -> ${String(extra).slice(0, 240)}` : ""}`);
  }
}

console.log("diagnostics privacy: nested redaction");
{
  const input = {
    version: "0.14.2",
    ok: 7,
    meta: {
      url: "https://secret.example/article",
      imageUrl: "https://secret.example/picture.png",
      nested: {
        pageText: "private page text",
        pixels: [1, 2, 3, 4],
        frame: { data: [5, 6, 7] },
        frameData: "raw frame bytes",
        title: "Private title",
        hostname: "secret.example",
        path: "/private/path",
        host: "secret.example",
      },
    },
  };
  const out = redactDiagnostics(input);
  check("nested url redacted", out.meta.url === "[redacted]", out.meta.url);
  check("nested imageUrl redacted", out.meta.imageUrl === "[redacted]", out.meta.imageUrl);
  check("deeply nested pageText redacted", out.meta.nested.pageText === "[redacted]", out.meta.nested.pageText);
  check("pixels redacted", out.meta.nested.pixels === "[redacted]", out.meta.nested.pixels);
  check("frame redacted", out.meta.nested.frame === "[redacted]", out.meta.nested.frame);
  check("frameData redacted", out.meta.nested.frameData === "[redacted]", out.meta.nested.frameData);
  check("title redacted", out.meta.nested.title === "[redacted]", out.meta.nested.title);
  check("hostname redacted", out.meta.nested.hostname === "[redacted]", out.meta.nested.hostname);
  check("path redacted", out.meta.nested.path === "[redacted]", out.meta.nested.path);
  check("host redacted", out.meta.nested.host === "[redacted]", out.meta.nested.host);
  check("safe numeric sibling kept", out.ok === 7);
  check("safe version kept", out.version === "0.14.2");
}

console.log("diagnostics privacy: case-insensitive redaction");
{
  const out = redactDiagnostics({
    URL: "https://case.example/url",
    ImageURL: "https://case.example/image",
    PageText: "case page text",
    Pixels: [9, 9],
    FRAME: "case frame",
    TITLE: "Case title",
    Hostname: "case.example",
    PATH: "/case/path",
    HOST: "case.example",
    safeCount: 42,
  });
  check("URL (upper) redacted", out.URL === "[redacted]", out.URL);
  check("ImageURL (mixed) redacted", out.ImageURL === "[redacted]", out.ImageURL);
  check("PageText (mixed) redacted", out.PageText === "[redacted]", out.PageText);
  check("Pixels (mixed) redacted", out.Pixels === "[redacted]", out.Pixels);
  check("FRAME (upper) redacted", out.FRAME === "[redacted]", out.FRAME);
  check("TITLE (upper) redacted", out.TITLE === "[redacted]", out.TITLE);
  check("Hostname (mixed) redacted", out.Hostname === "[redacted]", out.Hostname);
  check("PATH (upper) redacted", out.PATH === "[redacted]", out.PATH);
  check("HOST (upper) redacted", out.HOST === "[redacted]", out.HOST);
  check("safe case-insensitive sibling kept", out.safeCount === 42);
}

console.log("diagnostics privacy: arrays with nested sensitive objects");
{
  const out = redactDiagnostics([
    { url: "https://array.example/1", safe: 1 },
    { meta: { pageText: "hidden text", count: 2 } },
    [{ title: "hidden title", imageUrl: "https://array.example/2", ok: true }],
  ]);
  check("array item url redacted", out[0].url === "[redacted]", out[0].url);
  check("array item safe kept", out[0].safe === 1);
  check("array nested pageText redacted", out[1].meta.pageText === "[redacted]", out[1].meta.pageText);
  check("array nested count kept", out[1].meta.count === 2);
  check("inner array title redacted", out[2][0].title === "[redacted]", out[2][0].title);
  check("inner array imageUrl redacted", out[2][0].imageUrl === "[redacted]", out[2][0].imageUrl);
  check("inner array ok kept", out[2][0].ok === true);
}

console.log("diagnostics privacy: circular references and primitives");
{
  const circular = { safe: 1, counts: { imagesScanned: 5 } };
  circular.self = circular;
  const out = redactDiagnostics(circular);
  check("circular self becomes marker", out.self === "[circular]", out.self);
  check("circular safe value kept", out.safe === 1 && out.counts.imagesScanned === 5);

  const circularArray = [];
  circularArray.push(circularArray);
  const outArray = redactDiagnostics(circularArray);
  check("circular array becomes marker", outArray[0] === "[circular]", outArray[0]);

  check("null stays null", redactDiagnostics(null) === null);
  check("undefined stays undefined", redactDiagnostics(undefined) === undefined);
  check("number stays number", redactDiagnostics(12) === 12);
  check("string stays string", redactDiagnostics("plain") === "plain");
}

console.log("diagnostics report: safe counters and status remain available");
const settings = {
  enabled: true,
  blockAdult: true,
  shorts: true,
  shortsPlatforms: { youtube: true, instagram: false, facebook: true },
  customBlock: [{ id: "b1", hostname: "block-canary.invalid", enabled: true, includeSubdomains: true }],
  allowList: [{ id: "a1", hostname: "allow-canary.invalid", enabled: true, includeSubdomains: true }],
  customMessage: "DIAGNOSTICS_MESSAGE_CANARY",
  redirectUrl: "https://redirect-canary.invalid/DIAGNOSTICS_URL_CANARY",
  customKeywords: [{ id: "k1", text: "keyword-canary", enabled: true }],
  partnerEmail: "email-canary@example.invalid",
};
const engine = {
  ready: true,
  provider: "notsosafety-nano-experimental",
  ruleCount: 151,
  videoCapabilities: { poster: true, frameSampling: true },
  runtime: {
    executionProvider: "wasm",
    initialization: { outcome: "success", ms: 123 },
    inferenceCompleted: 7,
    inferenceFailed: 2,
    avgInferenceMs: 45,
    maxInferenceMs: 90,
    timeouts: 1,
    queueFailures: 3,
  },
};
const activity = {
  since: 1000,
  updatedAt: 2000,
  imagesScanned: 10,
  imagesFlagged: 2,
  videoFramesScanned: 4,
  videoFramesFlagged: 1,
  failedInference: 2,
  failureCodes: { "decode-failed": 2 },
  unavailableCaptures: 1,
  notScanned: 0,
  unavailableBuild: 0,
  queueFailures: 3,
  timeouts: 1,
  latencyCount: 10,
  latencyTotalMs: 450,
  latencyMaxMs: 90,
  latencyLastMs: 45,
};
const report = buildDiagnostic({
  settings,
  engine,
  aiAvailable: true,
  extensionVersion: "0.14.2",
  ruleMode: "redirect",
  ruleError: "",
  activity,
});

check("report is an object", report && typeof report === "object");
check("extensionVersion kept", report.extensionVersion === "0.14.2", report.extensionVersion);
check("buildType is model-backed", report.buildType === "model-backed", report.buildType);
check("runtimeState is ready", report.runtimeState === "ready", report.runtimeState);
check("protectionEnabled kept", report.protectionEnabled === true);
check("blockAdult kept", report.blockAdult === true);
check("ruleEngineAvailable kept", report.ruleEngineAvailable === true);
check("activeRuleCount kept", report.activeRuleCount === 151, report.activeRuleCount);
check("customBlockedCount kept", report.customBlockedCount === 1, report.customBlockedCount);
check("allowlistedCount kept", report.allowlistedCount === 1, report.allowlistedCount);
check("aiAvailable kept", report.aiAvailable === true);
check(
  "capabilities remain boolean status flags",
  report.capabilities &&
    typeof report.capabilities === "object" &&
    Object.keys(report.capabilities).length === 6 &&
    Object.values(report.capabilities).every((v) => typeof v === "boolean"),
  JSON.stringify(report.capabilities)
);
check(
  "capabilities reflect ready model and active rules",
  report.capabilities.websiteFiltering === true &&
    report.capabilities.imageScanning === true &&
    report.capabilities.videoFrameSampling === true,
  JSON.stringify(report.capabilities)
);
check(
  "shorts settings status kept",
  report.shorts.masterEnabled === true &&
    report.shorts.platforms.youtube === true &&
    report.shorts.platforms.instagram === false &&
    report.shorts.platforms.facebook === true
);
check("activity imagesScanned kept", report.activity.imagesScanned === 10);
check("activity imagesFlagged kept", report.activity.imagesFlagged === 2);
check("activity videoFramesScanned kept", report.activity.videoFramesScanned === 4);
check("activity videoFramesFlagged kept", report.activity.videoFramesFlagged === 1);
check("activity failedInference kept", report.activity.failedInference === 2);
check("activity failureCodes kept", report.activity.failureCodes["decode-failed"] === 2);
check("activity unavailableCaptures kept", report.activity.unavailableCaptures === 1);
check("activity queueFailures kept", report.activity.queueFailures === 3);
check("activity timeouts kept", report.activity.timeouts === 1);
check("activity averageLatencyMs computed", report.activity.averageLatencyMs === 45, report.activity.averageLatencyMs);
check(
  "activity successfulScanRatePercent computed",
  report.activity.successfulScanRatePercent === 87.5,
  report.activity.successfulScanRatePercent
);
check(
  "activity accuracy explicitly NOT MEASURED",
  report.activity.accuracy === "NOT MEASURED",
  report.activity.accuracy
);
check(
  "engine runtime initialization counters kept",
  report.engineRuntime &&
    report.engineRuntime.executionProvider === "wasm" &&
    report.engineRuntime.initializationOutcome === "success" &&
    report.engineRuntime.initializationMs === 123,
  JSON.stringify(report.engineRuntime)
);
check(
  "engine runtime inference counters kept",
  report.engineRuntime.inferenceCompleted === 7 &&
    report.engineRuntime.inferenceFailed === 2 &&
    report.engineRuntime.averageInferenceMs === 45 &&
    report.engineRuntime.maxInferenceMs === 90 &&
    report.engineRuntime.timeouts === 1 &&
    report.engineRuntime.queueFailures === 3,
  JSON.stringify(report.engineRuntime)
);
check(
  "featureAvailability kept",
  report.featureAvailability.domainBlocking === true &&
    report.featureAvailability.keywordBlocking === true &&
    report.featureAvailability.aiImageDetection === true
);
check("errorCategories empty for healthy engine", Array.isArray(report.errorCategories) && report.errorCategories.length === 0);
{
  const failing = buildDiagnostic({
    settings: { enabled: true, blockAdult: true, customBlock: [], allowList: [] },
    engine: { error: "engine-error-canary" },
    aiAvailable: false,
    extensionVersion: "0.14.2",
  });
  check(
    "engine error becomes safe category label only",
    failing.errorCategories.length === 1 &&
      failing.errorCategories[0] === "engine-error" &&
      !JSON.stringify(failing).includes("engine-error-canary"),
    JSON.stringify(failing.errorCategories)
  );
}

const reportJson = JSON.stringify(report);
for (const [label, canary] of [
  ["custom-block canary", settings.customBlock[0].hostname],
  ["allowlist canary", settings.allowList[0].hostname],
  ["custom-message canary", settings.customMessage],
  ["redirect URL canary", settings.redirectUrl],
  ["redirect URL canary fragment", "DIAGNOSTICS_URL_CANARY"],
  ["keyword canary", settings.customKeywords[0].text],
  ["email canary", settings.partnerEmail],
]) {
  check(`${label} absent from diagnostic report JSON`, !reportJson.includes(canary));
}
check("report has no raw customBlock field", !("customBlock" in report) && !("settings" in report));
check("report has no raw allowList field", !("allowList" in report));
check("report has no customMessage field", !("customMessage" in report));
check("report has no redirectUrl field", !("redirectUrl" in report));
check("report has no customKeywords field", !("customKeywords" in report));
check("report has no partnerEmail field", !("partnerEmail" in report));

const redactedActivity = redactDiagnostics(report.activity);
check(
  "redaction keeps safe activity counters and accuracy label",
  redactedActivity.imagesScanned === 10 &&
    redactedActivity.failedInference === 2 &&
    redactedActivity.failureCodes["decode-failed"] === 2 &&
    redactedActivity.queueFailures === 3 &&
    redactedActivity.accuracy === "NOT MEASURED",
  JSON.stringify(redactedActivity)
);
const redactedRuntime = redactDiagnostics(report.engineRuntime);
check(
  "redaction keeps safe engine runtime counters",
  redactedRuntime.executionProvider === "wasm" &&
    redactedRuntime.inferenceCompleted === 7 &&
    redactedRuntime.inferenceFailed === 2 &&
    redactedRuntime.initializationOutcome === "success",
  JSON.stringify(redactedRuntime)
);

console.log("diagnostics report: build labels and accuracy label");
{
  const base = { enabled: true, blockAdult: true, customBlock: [], allowList: [] };
  const modelBacked = buildDiagnostic({
    settings: base,
    engine: { ruleCount: 151 },
    aiAvailable: true,
    extensionVersion: "0.14.2",
  });
  const modelFree = buildModelFreeDiagnostic({
    settings: base,
    engine: { ruleCount: 151 },
    aiAvailable: false,
    extensionVersion: "0.14.2",
  });
  check("model-backed buildType label", modelBacked.buildType === "model-backed", modelBacked.buildType);
  check("model-backed aiAvailable stays separate", modelBacked.aiAvailable === true);
  check("model-free buildType label", modelFree.buildType === "model-free", modelFree.buildType);
  check("model-free aiAvailable stays separate", modelFree.aiAvailable === false);
  check("model-free runtimeState is unavailable", modelFree.runtimeState === "unavailable", modelFree.runtimeState);
  check(
    "model-backed report says accuracy NOT MEASURED",
    modelBacked.activity.accuracy === "NOT MEASURED",
    modelBacked.activity.accuracy
  );
  check(
    "model-free report says accuracy NOT MEASURED",
    modelFree.activity.accuracy === "NOT MEASURED",
    modelFree.activity.accuracy
  );
}

console.log(`\npassed=${passed} failed=${failed}`);
if (failed) {
  console.log(JSON.stringify(failures));
  process.exit(1);
}
