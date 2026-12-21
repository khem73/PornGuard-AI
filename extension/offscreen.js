// PornGuard AI offscreen document: the image-analysis runtime.
//
// A service worker is stopped after about 30 seconds and does not run
// WebAssembly well, so the model lives here, in a normal page. This file is
// provider-neutral: it asks provider_factory.js for the provider named in
// ai_config.js and shows an explicit unavailable state when no model is
// bundled. It never answers "safe" without a real model result.

import { AI_CONFIG, MODEL_FREE, MODEL_FREE_REASON } from "./ai_config.js";
import { NOTSOSAFETY_EXPECTED_SHA256 } from "./notsosafety_manifest.js";
import { createQueue } from "./queue.js";
import { validateEvidence } from "./evidence.js";
import { runCascade } from "./ai_orchestrator.js";
import {
  allowlistedProviderMetadata,
  createProvider as createRuntimeProvider,
  isAllowlistedProvider,
} from "./provider_factory.js";

const IDLE_CLOSE_MS = 5 * 60 * 1000;

function threadCount() {
  try {
    if (globalThis.crossOriginIsolated && typeof navigator !== "undefined" && navigator.hardwareConcurrency) {
      return Math.min(4, Math.max(1, navigator.hardwareConcurrency));
    }
  } catch (e) {}
  return 1;
}

function webgpuAvailable() {
  try {
    return typeof navigator !== "undefined" && !!navigator.gpu;
  } catch (e) {
    return false;
  }
}
const MAX_QUEUE = 8;
// Bounded internal inference deadline. Measured warm NudeNet inference in
// Edge is about 100-200 ms, so this gives a large safety margin while still
// bounding pending work. This is not a user setting. See
// V027_INFERENCE_TIMEOUT_AND_RECOVERY.md for the contract and limits.
const INFERENCE_TIMEOUT_MS = 10000;

let provider = null;
let providerLoading = null;
let unavailable = MODEL_FREE ? MODEL_FREE_REASON : null;
let lastWork = Date.now();
// Provider lifecycle generation. Every disposal (or provider change) bumps
// it, so an in-flight answer from the old provider is rejected as stale.
let providerGeneration = 0;
// A timed-out classify call that has not settled yet. While it is set, new
// inference work is refused so there is at most one outstanding operation.
let stalledProvider = null;
let requestSerial = 0;

// Runtime performance counters. They describe this offscreen page only and
// are never persisted; the page is recreated after five quiet minutes.
let initStartedAt = null;
let initMs = null;
let initOutcome = "not-started";
let initError = "";
let inferenceCompleted = 0;
let inferenceFailed = 0;
let inferenceTotalMs = 0;
let inferenceMaxMs = 0;
let timeoutCount = 0;
let queueFailures = 0;
let queueWaitCount = 0;
let queueWaitTotalMs = 0;
let queueWaitMaxMs = 0;
let rejectedLateResults = 0;
let stalledProviderCount = 0;
let providerRecreations = 0;
let preprocessingCompleted = 0;
let preprocessingTotalMs = 0;
let modelInferenceCompleted = 0;
let modelInferenceTotalMs = 0;
// Bounded recent latency samples (ms) for percentile measurement. Not persisted.
const latencySamples = [];
const MAX_LATENCY_SAMPLES = 500;

function shortError(err) {
  return String(err && err.message ? err.message : err).slice(0, 120);
}

function runtimeMetrics() {
  return {
    executionProvider: (provider && typeof provider.executionProvider === "function") ? provider.executionProvider() : (MODEL_FREE ? null : "wasm"),
    configuredExecutionProvider: (provider && typeof provider.configuredExecutionProvider === "function") ? provider.configuredExecutionProvider() : (MODEL_FREE ? null : "wasm"),
    confirmedExecutionProvider: (provider && typeof provider.confirmedExecutionProvider === "function") ? provider.confirmedExecutionProvider() : (MODEL_FREE ? null : null),
    initialization: {
      startedAt: initStartedAt,
      ms: initMs,
      outcome: initOutcome,
      error: initError,
    },
    inferenceCompleted,
    inferenceFailed,
    avgInferenceMs: inferenceCompleted ? Math.round(inferenceTotalMs / inferenceCompleted) : null,
    maxInferenceMs: inferenceCompleted ? Math.round(inferenceMaxMs) : null,
    timeouts: timeoutCount,
    queueFailures,
    queueMax: MAX_QUEUE,
    queueWaitCount,
    queueWaitAvgMs: queueWaitCount ? Math.round(queueWaitTotalMs / queueWaitCount) : null,
    queueWaitMaxMs: queueWaitCount ? Math.round(queueWaitMaxMs) : null,
    latencySamplesMs: latencySamples.slice(),
    rejectedLateResults,
    stalledProviders: stalledProviderCount,
    providerRecreations,
    preprocessingCompleted,
    avgPreprocessingMs: preprocessingCompleted ? Math.round(preprocessingTotalMs / preprocessingCompleted) : null,
    modelInferenceCompleted,
    avgModelInferenceMs: modelInferenceCompleted ? Math.round(modelInferenceTotalMs / modelInferenceCompleted) : null,
  };
}

const queue = createQueue(MAX_QUEUE);

// --------------------------------------------------------------- provider

async function getProvider() {
  if (MODEL_FREE || AI_CONFIG.provider === "none") {
    unavailable = MODEL_FREE_REASON;
    throw new Error(MODEL_FREE_REASON);
  }
  if (!isAllowlistedProvider(AI_CONFIG.provider)) {
    unavailable = "unsupported-provider";
    throw new Error("unsupported-provider");
  }
  const expected = allowlistedProviderMetadata(AI_CONFIG.provider);
  if (!expected || expected.model !== AI_CONFIG.model) {
    unavailable = "invalid-config";
    throw new Error("invalid-config");
  }
  if (provider) return provider;
  if (!providerLoading) {
    const startedGeneration = providerGeneration;
    providerLoading = (async () => {
      // Production call: only the config from ai_config.js. No loaders or
      // provider id from any message or setting reaches the factory.
      initStartedAt = Date.now();
      initMs = null;
      initOutcome = "pending";
      initError = "";
      const initStarted = performance.now();
      try {
        const created = await createRuntimeProvider({ config: AI_CONFIG });
        await created.load();
        initMs = Math.round(performance.now() - initStarted);
        initOutcome = "success";
        if (startedGeneration !== providerGeneration) {
          // Disposed or replaced while loading: release and fail closed.
          try {
            await created.dispose();
          } catch (err) {
            // ignore release errors
          }
          initOutcome = "failed";
          initError = "provider-stale";
          throw new Error("provider-stale");
        }
        provider = created;
        return created;
      } catch (err) {
        if (initOutcome === "pending") {
          initMs = Math.round(performance.now() - initStarted);
          initOutcome = "failed";
          initError = shortError(err);
        }
        throw err;
      }
    })();
  }
  try {
    return await providerLoading;
  } catch (err) {
    unavailable = String(err && err.message ? err.message : err);
    throw err;
  } finally {
    providerLoading = null;
  }
}

async function releaseProvider(active) {
  if (active && typeof active.dispose === "function") {
    try {
      await active.dispose();
    } catch (err) {
      // Closing the page is more important than a clean release.
    }
  }
}

async function disposeProvider() {
  providerGeneration += 1;
  requestSerial += 1;
  const active = provider;
  provider = null;
  stalledProvider = null;
  await releaseProvider(active);
}

// Retire the provider after a timed-out call finally settled. Disposing it
// gives the next request a clean model instance, and we never create a second
// instance while the timed-out call is still pending.
async function retireProvider(active) {
  if (provider !== active) return;
  providerGeneration += 1;
  requestSerial += 1;
  provider = null;
  if (stalledProvider === active) stalledProvider = null;
  providerRecreations += 1;
  await releaseProvider(active);
}

// Run classify with a bounded deadline. A timeout returns an explicit error,
// never a verdict. A late result is ignored: it is not validated, returned or
// stored. While the timed-out call is pending, further inference is refused.
function classifyWithDeadline(active, payload, startedGeneration) {
  if (stalledProvider) return Promise.resolve({ error: "inference-timeout", reason: "provider-stalled" });
  const token = ++requestSerial;
  return new Promise((resolve, reject) => {
    let done = false;
    const callStarted = performance.now();
    const recordSettled = (ok) => {
      if (!ok) {
        inferenceFailed += 1;
        return;
      }
      const ms = Math.max(0, performance.now() - callStarted);
      inferenceCompleted += 1;
      inferenceTotalMs += ms;
      inferenceMaxMs = Math.max(inferenceMaxMs, ms);
      latencySamples.push(Math.round(ms));
      if (latencySamples.length > MAX_LATENCY_SAMPLES) latencySamples.shift();
    };
    const timer = setTimeout(() => {
      if (done) return;
      done = true;
      requestSerial += 1;
      timeoutCount += 1;
      inferenceFailed += 1;
      if (provider === active && startedGeneration === providerGeneration) {
        stalledProvider = active;
        stalledProviderCount += 1;
      }
      resolve({ error: "inference-timeout" });
    }, INFERENCE_TIMEOUT_MS);
    Promise.resolve()
      .then(() => active.classify(payload))
      .then(
        (result) => {
          if (done) {
            // Late result after the deadline: drop it, then retire the
            // provider once the old operation has actually settled.
            rejectedLateResults += 1;
            if (stalledProvider === active) stalledProvider = null;
            retireProvider(active);
            return;
          }
          done = true;
          clearTimeout(timer);
          if (token !== requestSerial || startedGeneration !== providerGeneration) {
            recordSettled(false);
            resolve({ error: "stale-provider" });
            return;
          }
          if (result && result.timings) {
            if (typeof result.timings.preprocessingMs === "number") {
              preprocessingCompleted += 1;
              preprocessingTotalMs += result.timings.preprocessingMs;
            }
            if (typeof result.timings.inferenceMs === "number") {
              modelInferenceCompleted += 1;
              modelInferenceTotalMs += result.timings.inferenceMs;
            }
          }
          recordSettled(!(result && result.error));
          resolve(result);
        },
        (err) => {
          if (done) {
            rejectedLateResults += 1;
            if (stalledProvider === active) stalledProvider = null;
            retireProvider(active);
            return;
          }
          done = true;
          clearTimeout(timer);
          recordSettled(false);
          reject(err);
        }
      );
  });
}

// The provider answer must carry valid normalized evidence for this provider,
// model and model version. A missing or invalid evidence object is an error,
// never a safe picture.
function checkProviderResult(result) {
  if (!result || typeof result !== "object" || Array.isArray(result)) {
    return { error: "ai-failed", reason: "malformed-result" };
  }
  if (result.error) return result;
  if (result.evidence === undefined) {
    return { error: "ai-failed", reason: "missing-evidence" };
  }
  const meta = allowlistedProviderMetadata(AI_CONFIG.provider);
  if (!meta) return { error: "ai-failed", reason: "unsupported-provider" };
  const invalid = validateEvidence(result.evidence, {
    knownProviders: [AI_CONFIG.provider],
    expectedModel: AI_CONFIG.model,
    allowedVersions: [meta.modelVersion],
  });
  if (invalid) return { error: "ai-failed", reason: `invalid-evidence:${invalid}` };
  if (result.evidence.provider !== meta.id) {
    return { error: "ai-failed", reason: "provider-mismatch" };
  }
  if (result.evidence.model !== meta.model) {
    return { error: "ai-failed", reason: "model-mismatch" };
  }
  if (result.evidence.modelVersion !== meta.modelVersion) {
    return { error: "ai-failed", reason: "model-version-mismatch" };
  }
  return null;
}

// Direct helper used by the browser self-test page and by other extension
// pages. It uses the same provider and returns the same verdict shape.
export async function classifyImage(bytes, sensitivity = "medium", mime = "image/jpeg") {
  if (stalledProvider) throw new Error("inference-timeout");
  const startedGeneration = providerGeneration;
  const active = await getProvider();
  if (startedGeneration !== providerGeneration) throw new Error("provider-stale");
  const payload = { bytes, sensitivity, mime };
  const cascade = await runCascade({
    image: payload,
    primary: async (img) => classifyWithDeadline(active, img, startedGeneration),
    secondary: null,
    thresholds: { explicitThreshold: 0.5, suggestiveThreshold: 0.5, ambiguityMargin: 0.1 },
    primaryTimeoutMs: 0,
    secondaryTimeoutMs: INFERENCE_TIMEOUT_MS,
  });
  if (startedGeneration !== providerGeneration) throw new Error("provider-stale");
  const primaryResult = cascade && cascade.primary;
  if (primaryResult && primaryResult.error) {
    const reason = String(primaryResult.error);
    if (/timeout|stalled/i.test(reason)) throw new Error("inference-timeout");
    throw new Error(reason);
  }
  const primaryEvidence = (primaryResult && primaryResult.evidence) ? primaryResult.evidence : primaryResult;
  if (!primaryEvidence || primaryEvidence.status !== "ok") {
    throw new Error((primaryEvidence && primaryEvidence.error) || "invalid-evidence");
  }
  const fused = cascade.fused;
  const result = {
    verdict: (primaryResult && primaryResult.verdict) ? primaryResult.verdict : (primaryEvidence.category === "ordinary" ? "safe" : primaryEvidence.category),
    explicit_score: (primaryResult && typeof primaryResult.explicit_score === "number") ? primaryResult.explicit_score : (typeof primaryEvidence.explicitScore === "number" ? primaryEvidence.explicitScore : 0),
    suggestive_score: (primaryResult && typeof primaryResult.suggestive_score === "number") ? primaryResult.suggestive_score : (typeof primaryEvidence.suggestiveScore === "number" ? primaryEvidence.suggestiveScore : 0),
    sensitivity,
    modelVersion: (primaryResult && primaryResult.modelVersion) ? primaryResult.modelVersion : (primaryEvidence.modelVersion || null),
        evidence: primaryEvidence,
    labels: Array.isArray(primaryResult && primaryResult.labels) ? primaryResult.labels : (Array.isArray(primaryEvidence.classes) ? primaryEvidence.classes.map((c) => c.label) : []),
    ms: (primaryResult && typeof primaryResult.ms === "number") ? primaryResult.ms : 0,
    forceUncertain: Boolean(fused && fused.category === "uncertain"),
    orchestration: {
      version: cascade.version,
      stages: cascade.stages,
      secondaryInvoked: cascade.secondaryInvoked,
      fusedCategory: fused ? fused.category : null,
      fusedReasonCode: fused ? fused.reasonCode : null,
      contributors: fused ? fused.contributors : [],
    },
  };
  const invalid = checkProviderResult(result);
  if (invalid) throw new Error(invalid.reason || invalid.error);
  return result;
}

// --------------------------------------------------------------------- queue

function enqueue(task) {
  return queue.enqueue(task).finally(() => {
    lastWork = Date.now();
  });
}

// ------------------------------------------------------------------ messages

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (!msg || msg.target !== "offscreen") return false;
  // Only extension pages (the background worker and our own pages) may talk
  // to this page. A content script runs under the web page origin, so its
  // sender.url is http/https, never chrome-extension://.
  if (sender) {
    if (typeof sender.url === "string" && sender.url.length > 0) {
      if (!sender.url.startsWith("chrome-extension://")) return false;
    } else if (sender.tab) {
      return false;
    }
  }

  if (msg.type === "classifyBytes") {
    const hasBytes64 = typeof msg.bytes64 === "string" && msg.bytes64.length > 0 && msg.bytes64.length <= 20 * 1024 * 1024;
    const hasBytes = msg.bytes instanceof Uint8Array && msg.bytes.length > 0 && msg.bytes.length <= 12 * 1024 * 1024;
    if (!hasBytes64 && !hasBytes) {
      sendResponse({ error: "invalid-request" });
      return false;
    }
    if (MODEL_FREE || AI_CONFIG.provider === "none") {
      sendResponse({ error: "ai-unavailable", reason: MODEL_FREE_REASON, modelFree: true });
      return false;
    }
    if (unavailable) {
      sendResponse({ error: "ai-unavailable", reason: unavailable });
      return false;
    }
    const enqueuedAt = performance.now();
    enqueue(async () => {
      const waitMs = Math.max(0, performance.now() - enqueuedAt);
      queueWaitCount += 1;
      queueWaitTotalMs += waitMs;
      if (waitMs > queueWaitMaxMs) queueWaitMaxMs = waitMs;
      const startedGeneration = providerGeneration;
      if (stalledProvider) return { error: "inference-timeout", reason: "provider-stalled" };
      const active = await getProvider();
      if (startedGeneration !== providerGeneration) return { error: "stale-provider" };
      const payload = {
        bytes64: msg.bytes64,
        bytes: msg.bytes,
        mime: typeof msg.mime === "string" ? msg.mime : "image/jpeg",
        sensitivity: typeof msg.sensitivity === "string" ? msg.sensitivity : "medium",
      };
      const cascade = await runCascade({
        image: payload,
        primary: async (img) => classifyWithDeadline(active, img, startedGeneration),
        secondary: null,
        thresholds: { explicitThreshold: 0.5, suggestiveThreshold: 0.5, ambiguityMargin: 0.1 },
        primaryTimeoutMs: 0,
        secondaryTimeoutMs: INFERENCE_TIMEOUT_MS,
      });
      if (startedGeneration !== providerGeneration) return { error: "stale-provider" };
      const primaryResult = cascade && cascade.primary;
      if (primaryResult && primaryResult.error) {
        const reason = String(primaryResult.error);
        if (/timeout|stalled/i.test(reason)) return { error: "inference-timeout", reason };
        return { error: "ai-failed", reason };
      }
      const primaryEvidence = (primaryResult && primaryResult.evidence) ? primaryResult.evidence : primaryResult;
      if (!primaryEvidence || primaryEvidence.status !== "ok") {
        return { error: "ai-failed", reason: (primaryEvidence && primaryEvidence.error) || "invalid-evidence" };
      }
      const fused = cascade.fused;
      const forcedUncertain = Boolean(fused && fused.category === "uncertain");
      const result = {
        verdict: (primaryResult && primaryResult.verdict) ? primaryResult.verdict : (primaryEvidence.category === "ordinary" ? "safe" : primaryEvidence.category),
        explicit_score: (primaryResult && typeof primaryResult.explicit_score === "number") ? primaryResult.explicit_score : (typeof primaryEvidence.explicitScore === "number" ? primaryEvidence.explicitScore : 0),
        suggestive_score: (primaryResult && typeof primaryResult.suggestive_score === "number") ? primaryResult.suggestive_score : (typeof primaryEvidence.suggestiveScore === "number" ? primaryEvidence.suggestiveScore : 0),
        sensitivity: payload.sensitivity,
        modelVersion: (primaryResult && primaryResult.modelVersion) ? primaryResult.modelVersion : (primaryEvidence.modelVersion || null),
        evidence: primaryEvidence,
        forceUncertain: forcedUncertain,
        orchestration: {
          version: cascade.version,
          stages: cascade.stages,
          secondaryInvoked: cascade.secondaryInvoked,
          fusedCategory: fused ? fused.category : null,
          fusedReasonCode: fused ? fused.reasonCode : null,
          contributors: fused ? fused.contributors : [],
        },
      };
      const invalid = checkProviderResult(result);
      return invalid || result;
    })
      .then((result) => {
        if (result && result.error === "busy") queueFailures += 1;
        sendResponse(result);
      })
      .catch((err) => {
        const reason = String(err && err.message ? err.message : err);
        const missing = /HTTP 404/.test(reason);
        sendResponse({
          error: missing ? "ai-unavailable" : "ai-failed",
          reason: missing ? MODEL_FREE_REASON : reason,
        });
      });
    return true;
  }

  if (msg.type === "warmUp") {
    if (MODEL_FREE || AI_CONFIG.provider === "none") {
      sendResponse({ error: "ai-unavailable", reason: MODEL_FREE_REASON, modelFree: true });
      return false;
    }
    const started = performance.now();
    enqueue(async () => {
      await getProvider();
      return { ready: true, ms: Math.round(performance.now() - started) };
    })
      .then(sendResponse)
      .catch((err) => sendResponse({ error: "ai-unavailable", reason: String(err) }));
    return true;
  }

  if (msg.type === "status") {
    const meta = allowlistedProviderMetadata(AI_CONFIG.provider);
    sendResponse({
      ready: Boolean(provider && provider.isReady()),
      loading: Boolean(providerLoading),
      unavailable,
      modelFree: MODEL_FREE,
      provider: AI_CONFIG.provider,
      providerAllowlisted: isAllowlistedProvider(AI_CONFIG.provider),
      model: AI_CONFIG.model,
      modelVersion: meta ? meta.modelVersion : null,
      modelSha256: MODEL_FREE ? null : NOTSOSAFETY_EXPECTED_SHA256,
      evidenceSchema: meta ? meta.evidenceSchema : null,
      queue: queue.getLength(),
      labels: MODEL_FREE ? 0 : AI_CONFIG.labelCount,
      threads: (provider && typeof provider.threads === "function") ? provider.threads() : (MODEL_FREE ? 0 : threadCount()),
            executionProvider: (provider && typeof provider.executionProvider === "function") ? provider.executionProvider() : (MODEL_FREE ? null : "wasm"),
      runtime: MODEL_FREE ? null : runtimeMetrics(),
      videoCapabilities: MODEL_FREE ? null : (provider && provider.isReady() ? { poster: true, frameSampling: true } : null),
    });
    return false;
  }

  if (msg.type === "close") {
    disposeProvider().finally(() => window.close());
    return false;
  }

  return false;
});

// Close this page after 5 quiet minutes so the model does not hold memory.
let idleTimer = null;
idleTimer = setInterval(() => {
  if (queue.getLength() === 0 && Date.now() - lastWork > IDLE_CLOSE_MS) {
    clearInterval(idleTimer);
    disposeProvider().finally(() => window.close());
  }
}, 30 * 1000);

window.addEventListener("pagehide", () => {
  disposeProvider();
});
