// PornGuard AI activity statistics. Pure functions only.
//
// All totals are scan attempts, not unique media items. Counters are stored in
// chrome.storage.local under `activity`. The helpers keep every counter a
// non-negative integer and never store URLs, page text, frames or matched text.

export const ACTIVITY_VERSION = 1;
export const ACTIVITY_UNIT = "scan-attempts";

export function emptyActivity(now = Date.now()) {
  return {
    version: ACTIVITY_VERSION,
    since: now,
    updatedAt: now,
    unit: ACTIVITY_UNIT,
    imagesScanned: 0,
    imagesFlagged: 0,
    videoFramesScanned: 0,
    videoFramesFlagged: 0,
    failedInference: 0,
    // Count per failure code, for example decode-failed or inference-timeout.
    // Empty when no inference has failed. Never contains URLs or media data.
    failureCodes: {},
    unavailableCaptures: 0,
    notScanned: 0,
    unavailableBuild: 0,
    queueFailures: 0,
    timeouts: 0,
    latencyCount: 0,
    latencyTotalMs: 0,
    latencyMaxMs: 0,
    latencyLastMs: 0,
  };
}

const COUNTERS = [
  "imagesScanned",
  "imagesFlagged",
  "videoFramesScanned",
  "videoFramesFlagged",
  "failedInference",
  "unavailableCaptures",
  "notScanned",
  "unavailableBuild",
  "queueFailures",
  "timeouts",
  "latencyCount",
  "latencyTotalMs",
  "latencyMaxMs",
  "latencyLastMs",
];

function nonNegativeInt(value) {
  const n = Number(value);
  if (!Number.isFinite(n) || n < 0) return 0;
  return Math.min(Math.floor(n), 1_000_000_000);
}

export const MAX_FAILURE_CODES = 20;
export const FAILURE_CODE_PATTERN = /^[a-z0-9-]{1,40}$/;

function normalizeFailureCodes(value) {
  const out = {};
  if (!value || typeof value !== "object" || Array.isArray(value)) return out;
  for (const [code, count] of Object.entries(value)) {
    if (!FAILURE_CODE_PATTERN.test(code)) continue;
    const n = nonNegativeInt(count);
    if (n <= 0) continue;
    if (Object.keys(out).length >= MAX_FAILURE_CODES) break;
    out[code] = n;
  }
  return out;
}

export function normalizeActivity(value, now = Date.now()) {
  const base = emptyActivity(now);
  if (!value || typeof value !== "object" || Array.isArray(value)) return base;
  const out = { ...base };
  if (Number.isFinite(Number(value.since)) && Number(value.since) > 0) out.since = Number(value.since);
  if (Number.isFinite(Number(value.updatedAt)) && Number(value.updatedAt) > 0) out.updatedAt = Number(value.updatedAt);
  for (const key of COUNTERS) out[key] = nonNegativeInt(value[key]);
  out.failureCodes = normalizeFailureCodes(value.failureCodes);
  return out;
}

function addFailureCode(activity, code) {
  const key = FAILURE_CODE_PATTERN.test(code) ? code : "unknown";
  const codes = activity.failureCodes && typeof activity.failureCodes === "object" ? activity.failureCodes : {};
  if (!(key in codes) && Object.keys(codes).length >= MAX_FAILURE_CODES) return;
  codes[key] = Math.min(1_000_000_000, nonNegativeInt(codes[key]) + 1);
  activity.failureCodes = codes;
}

const VALID_VERDICTS = ["safe", "explicit", "suggestive"];

// One classification request to the local AI path. `verdict` is a real verdict
// string or null. `errorCode` explains a failure. A failed request is never
// counted as scanned or clean.
export function recordAttempt(activity, { kind = "image", verdict = null, errorCode = "", latencyMs = null } = {}) {
  const ok = VALID_VERDICTS.includes(verdict);
  const code = String(errorCode || "");
  if (ok) {
    if (kind === "video_frame") {
      activity.videoFramesScanned += 1;
      if (verdict === "explicit" || verdict === "suggestive") activity.videoFramesFlagged += 1;
    } else {
      activity.imagesScanned += 1;
      if (verdict === "explicit" || verdict === "suggestive") activity.imagesFlagged += 1;
    }
    if (typeof latencyMs === "number" && Number.isFinite(latencyMs) && latencyMs >= 0) {
      const ms = Math.round(latencyMs);
      activity.latencyCount += 1;
      activity.latencyTotalMs += ms;
      activity.latencyLastMs = ms;
      if (ms > activity.latencyMaxMs) activity.latencyMaxMs = ms;
    }
    return activity;
  }
  if (code === "model-not-bundled" || code === "model-free") {
    activity.unavailableBuild += 1;
    return activity;
  }
  // A busy queue is transient backpressure, not a terminal inference failure.
  // It is counted under queueFailures and retried by the caller; it must not
  // be added to failedInference or to the success-rate denominator as a
  // failure of the model.
  if (code === "busy") {
    activity.queueFailures += 1;
    return activity;
  }
  activity.failedInference += 1;
  if (code === "inference-timeout") activity.timeouts += 1;
  addFailureCode(activity, code);
  return activity;
}

// Separate media events reported by the content script. No page data is sent.
export function recordEvent(activity, event, count = 1) {
  const n = Math.min(1000, Math.max(1, nonNegativeInt(count) || 1));
  if (event === "captureUnavailable") activity.unavailableCaptures += n;
  else if (event === "notScanned") activity.notScanned += n;
  return activity;
}

export function averageLatencyMs(activity) {
  if (!activity || !activity.latencyCount) return null;
  return Math.round(activity.latencyTotalMs / activity.latencyCount);
}

// Successful scan rate over the attempts that produced either a valid verdict
// or an inference failure. Model-free/unavailable attempts are excluded and
// shown separately. Returns null when there is no usable denominator.
export function successfulScanRate(activity) {
  if (!activity) return null;
  const success = activity.imagesScanned + activity.videoFramesScanned;
  const total = success + activity.failedInference;
  if (total === 0) return null;
  return Math.round((success / total) * 1000) / 10;
}

export const ACTIVITY_DEFINITIONS = [
  {
    key: "imagesScanned",
    label: "Successfully scanned images",
    definition: "Image classification requests that returned a valid local verdict. One count per request; a shared URL is requested once per page load. Poster images count as images.",
  },
  {
    key: "imagesFlagged",
    label: "Flagged images",
    definition: "Successful image scans whose verdict was explicit or suggestive.",
  },
  {
    key: "videoFramesScanned",
    label: "Successfully captured and scanned video frames",
    definition: "A video frame that was captured from the video element and classified with a valid local verdict. One count per frame attempt.",
  },
  {
    key: "videoFramesFlagged",
    label: "Flagged video frames",
    definition: "Scanned video frames whose verdict was explicit or suggestive.",
  },
  {
    key: "failedInference",
    label: "Failed inference attempts",
    definition: "Requests that reached the AI path but did not return a valid verdict (for example engine error, invalid result, fetch/decode failure, busy queue or timeout). Never counted as clean.",
  },
  {
    key: "unavailableCaptures",
    label: "Unavailable captures",
    definition: "Video frame sampling points where the browser could not provide frame pixels (for example a cross-origin video). Counted once per video per page.",
  },
  {
    key: "notScanned",
    label: "Items not scanned",
    definition: "Media elements seen on a page that were not sent to the model because AI image detection was unavailable or turned off. Counted once per element per page load.",
  },
  {
    key: "unavailableBuild",
    label: "Model-unavailable attempts",
    definition: "Classification requests received while the build or engine reported the model unavailable (for example a model-free build). Never counted as scanned or clean, and kept separate from inference failures.",
  },
  {
    key: "queueFailures",
    label: "Queue backpressure (busy)",
    definition: "Classification requests refused because the local inference queue was full. Transient backpressure: the caller retries or defers the work. Never counted as a successful scan or as a model failure.",
  },
  {
    key: "timeouts",
    label: "Inference timeouts",
    definition: "Requests that reached inference and exceeded the bounded deadline. Also counted as failed inference attempts. Never counted as clean.",
  },
  {
    key: "failureCodes",
    label: "Failures by code",
    definition: "Failed inference attempts grouped by cause, for example decode-failed, fetch-failed, ai-failed or inference-timeout. Busy backpressure and model-unavailable attempts are kept in their own counters. Never contains URLs or media data.",
  },
];

export const ACTIVITY_UNIT_NOTE =
  "All totals are scan attempts, not unique media items. Failed scans and unavailable captures are never counted as clean results.";
